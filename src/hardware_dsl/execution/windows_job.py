"""Windows suspended launch and job containment; standard-library ctypes only."""
import ctypes as c
from ctypes import wintypes as w
import os
import subprocess
import threading
import time

from .diagnostics import ExecutionError, ResourceLimitError

SIZE = c.c_size_t


class BasicLimit(c.Structure):
    _fields_ = [('process_time', c.c_longlong), ('job_time', c.c_longlong),
                ('flags', w.DWORD), ('min_ws', SIZE), ('max_ws', SIZE),
                ('active_limit', w.DWORD), ('affinity', SIZE),
                ('priority', w.DWORD), ('scheduling', w.DWORD)]


class IO(c.Structure):
    _fields_ = [(n, c.c_ulonglong) for n in ('ro', 'wo', 'oo', 'rb', 'wb', 'ob')]


class ExtendedLimit(c.Structure):
    _fields_ = [('basic', BasicLimit), ('io', IO), ('process_memory', SIZE),
                ('job_memory', SIZE), ('peak_process', SIZE), ('peak_job', SIZE)]


class Accounting(c.Structure):
    _fields_ = [(n, c.c_longlong) for n in ('user', 'kernel', 'period_user', 'period_kernel')] + [
        (n, w.DWORD) for n in ('faults', 'total', 'active', 'terminated')]


class Security(c.Structure):
    _fields_ = [('length', w.DWORD), ('descriptor', c.c_void_p), ('inherit', w.BOOL)]


class Startup(c.Structure):
    _fields_ = [('cb', w.DWORD), ('reserved', w.LPWSTR), ('desktop', w.LPWSTR),
                ('title', w.LPWSTR)] + [(n, w.DWORD) for n in
                ('x', 'y', 'xsize', 'ysize', 'xcount', 'ycount', 'fill', 'flags')] + [
                ('show', w.WORD), ('reserved_count', w.WORD), ('reserved_bytes', c.c_void_p),
                ('stdin', w.HANDLE), ('stdout', w.HANDLE), ('stderr', w.HANDLE)]


class StartupEx(c.Structure):
    _fields_ = [('startup', Startup), ('attributes', c.c_void_p)]


class ProcessInfo(c.Structure):
    _fields_ = [('process', w.HANDLE), ('thread', w.HANDLE), ('pid', w.DWORD), ('tid', w.DWORD)]


def kernel():
    if os.name != 'nt':
        raise ExecutionError('EXECUTION_UNAVAILABLE', 'Windows job backend required')
    k = c.WinDLL('kernel32', use_last_error=True)
    signatures = {
        'CreateJobObjectW': ([c.c_void_p, w.LPCWSTR], w.HANDLE),
        'SetInformationJobObject': ([w.HANDLE, c.c_int, c.c_void_p, w.DWORD], w.BOOL),
        'QueryInformationJobObject': ([w.HANDLE, c.c_int, c.c_void_p, w.DWORD, c.c_void_p], w.BOOL),
        'AssignProcessToJobObject': ([w.HANDLE, w.HANDLE], w.BOOL),
        'TerminateJobObject': ([w.HANDLE, w.UINT], w.BOOL),
        'TerminateProcess': ([w.HANDLE, w.UINT], w.BOOL),
        'CloseHandle': ([w.HANDLE], w.BOOL),
        'OpenProcess': ([w.DWORD, w.BOOL, w.DWORD], w.HANDLE),
        'OpenThread': ([w.DWORD, w.BOOL, w.DWORD], w.HANDLE),
        'CancelSynchronousIo': ([w.HANDLE], w.BOOL),
        'CreatePipe': ([c.POINTER(w.HANDLE), c.POINTER(w.HANDLE), c.POINTER(Security), w.DWORD], w.BOOL),
        'SetHandleInformation': ([w.HANDLE, w.DWORD, w.DWORD], w.BOOL),
        'CreateFileW': ([w.LPCWSTR, w.DWORD, w.DWORD, c.POINTER(Security), w.DWORD, w.DWORD, w.HANDLE], w.HANDLE),
        'InitializeProcThreadAttributeList': ([c.c_void_p, w.DWORD, w.DWORD, c.POINTER(SIZE)], w.BOOL),
        'UpdateProcThreadAttribute': ([c.c_void_p, w.DWORD, SIZE, c.c_void_p, SIZE, c.c_void_p, c.c_void_p], w.BOOL),
        'DeleteProcThreadAttributeList': ([c.c_void_p], None),
        'CreateProcessW': ([w.LPCWSTR, w.LPWSTR, c.c_void_p, c.c_void_p, w.BOOL, w.DWORD,
                            c.c_void_p, w.LPCWSTR, c.POINTER(StartupEx), c.POINTER(ProcessInfo)], w.BOOL),
        'ResumeThread': ([w.HANDLE], w.DWORD),
        'WaitForSingleObject': ([w.HANDLE, w.DWORD], w.DWORD),
        'GetExitCodeProcess': ([w.HANDLE, c.POINTER(w.DWORD)], w.BOOL),
        'WriteFile': ([w.HANDLE, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p], w.BOOL),
        'ReadFile': ([w.HANDLE, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p], w.BOOL),
        'PeekNamedPipe': ([w.HANDLE, c.c_void_p, w.DWORD, c.c_void_p, c.POINTER(w.DWORD), c.c_void_p], w.BOOL),
    }
    for name, (args, result) in signatures.items():
        fn = getattr(k, name)
        fn.argtypes, fn.restype = args, result
    return k


def checked(ok):
    if not ok:
        raise c.WinError(c.get_last_error())


class WindowsJob:
    """Own every handle. Assignment precedes the first instruction of the worker."""
    def __init__(self, command, memory_bytes):
        self.k = kernel()
        self.handles = []
        self.job = self.process = self.reader = self.writer = None
        self.write_thread = None
        self.write_error = None
        self.cancel_write = threading.Event()
        self.pid = None
        self.metrics = {}
        self.monitored = {}
        try:
            self.job = self.own(self.k.CreateJobObjectW(None, None))
            limits = ExtendedLimit()
            limits.basic.flags = 0x100 | 0x200 | 0x2000  # process/job commit; kill-on-close
            limits.process_memory = limits.job_memory = memory_bytes
            checked(self.k.SetInformationJobObject(self.job, 9, c.byref(limits), c.sizeof(limits)))
            security = Security(c.sizeof(Security), None, True)
            read_in, write_in, read_out, write_out = (w.HANDLE() for _ in range(4))
            checked(self.k.CreatePipe(c.byref(read_in), c.byref(write_in), c.byref(security), 65536))
            child_in, self.writer = self.own(read_in.value), self.own(write_in.value)
            checked(self.k.CreatePipe(c.byref(read_out), c.byref(write_out), c.byref(security), 65536))
            self.reader, child_out = self.own(read_out.value), self.own(write_out.value)
            checked(self.k.SetHandleInformation(self.reader, 1, 0))
            checked(self.k.SetHandleInformation(self.writer, 1, 0))
            null = self.own(self.k.CreateFileW('NUL', 0x40000000, 3, c.byref(security), 3, 0, None))
            size = SIZE()
            self.k.InitializeProcThreadAttributeList(None, 1, 0, c.byref(size))
            attributes = c.create_string_buffer(size.value)
            checked(self.k.InitializeProcThreadAttributeList(attributes, 1, 0, c.byref(size)))
            try:
                inherited = (w.HANDLE * 3)(child_in, child_out, null)
                checked(self.k.UpdateProcThreadAttribute(attributes, 0, 0x20002, inherited,
                                                         c.sizeof(inherited), None, None))
                startup = StartupEx()
                startup.startup.cb = c.sizeof(startup)
                startup.startup.flags = 0x100  # STARTF_USESTDHANDLES
                startup.startup.stdin, startup.startup.stdout, startup.startup.stderr = child_in, child_out, null
                startup.attributes = c.cast(attributes, c.c_void_p)
                info = ProcessInfo()
                cmd = c.create_unicode_buffer(subprocess.list2cmdline(command))
                checked(self.k.CreateProcessW(command[0], cmd, None, None, True,
                    0x4 | 0x80000 | 0x8000000, None, None, c.byref(startup), c.byref(info)))
                self.process = self.own(info.process)
                thread = self.own(info.thread)
                self.pid = info.pid
                try:
                    checked(self.k.AssignProcessToJobObject(self.job, self.process))
                except BaseException:
                    self.k.TerminateProcess(self.process, 1)  # still suspended; no descendants
                    raise
                if self.k.ResumeThread(thread) == 0xffffffff:
                    raise c.WinError(c.get_last_error())
                self.close_handle(thread)
            finally:
                self.k.DeleteProcThreadAttributeList(attributes)
            for handle in (child_in, child_out, null):
                self.close_handle(handle)
        except BaseException:
            self.close()
            raise

    def own(self, handle):
        if not handle or handle == c.c_void_p(-1).value:
            raise c.WinError(c.get_last_error())
        self.handles.append(handle)
        return handle

    def close_handle(self, handle):
        if handle in self.handles:
            self.k.CloseHandle(handle)
            self.handles.remove(handle)

    def active(self):
        value = Accounting()
        checked(self.k.QueryInformationJobObject(self.job, 1, c.byref(value), c.sizeof(value), None))
        return value.active

    def pids(self):
        """Query membership, including a venv redirector's actual interpreter."""
        class ProcessList(c.Structure):
            _fields_ = [('assigned', w.DWORD), ('count', w.DWORD), ('ids', SIZE * 128)]
        value = ProcessList()
        checked(self.k.QueryInformationJobObject(self.job, 3, c.byref(value), c.sizeof(value), None))
        return list(value.ids[:value.count])

    def memory_peaks(self):
        class Counters(c.Structure):
            _fields_ = [('cb', w.DWORD), ('faults', w.DWORD)] + [
                (n, SIZE) for n in ('peak', 'working', 'qpp', 'qp', 'qpnp', 'qnp', 'page', 'peakpage')]
        psapi = c.WinDLL('psapi', use_last_error=True)
        psapi.GetProcessMemoryInfo.argtypes = (w.HANDLE, c.POINTER(Counters), w.DWORD)
        for pid in self.pids():
            if pid not in self.monitored:
                handle = self.k.OpenProcess(0x100000 | 0x0400 | 0x0010, False, pid)
                if handle:
                    self.monitored[pid] = (self.own(handle), 0)
        for pid, (handle, old) in list(self.monitored.items()):
            value = Counters()
            value.cb = c.sizeof(value)
            if psapi.GetProcessMemoryInfo(handle, c.byref(value), value.cb):
                self.monitored[pid] = (handle, max(old, value.peak))
        return max((peak for _, peak in self.monitored.values()), default=0)

    def exchange(self, request, deadline, result_limit, source_id):
        """One bounded writer; polling reads never wait for missing bytes."""
        def write():
            try:
                for offset in range(0, len(request), 4096):
                    if self.cancel_write.is_set():
                        break
                    data = request[offset:offset+4096]
                    written = w.DWORD()
                    checked(self.k.WriteFile(self.writer, data, len(data), c.byref(written), None))
                    if written.value != len(data):
                        raise OSError('Short pipe write')
            except OSError as exc:
                self.write_error = str(exc)
            # Keep handle ownership in supervisor; request is length-prefixed.
        self.write_thread = threading.Thread(target=write, daemon=True)
        self.write_thread.start()
        output = bytearray()
        expected = None
        sampled_at = 0
        while True:
            if time.monotonic() >= deadline:
                raise ResourceLimitError('RESOURCE_TIME_LIMIT', source_id=source_id, limit=10)
            if time.monotonic() - sampled_at >= .05:
                self.memory_peaks()
                sampled_at = time.monotonic()
            available = w.DWORD()
            ok = self.k.PeekNamedPipe(self.reader, None, 0, None, c.byref(available), None)
            if not ok and c.get_last_error() != 109:
                raise c.WinError(c.get_last_error())
            if available.value:
                size = min(65536, available.value, result_limit + 5 - len(output))
                if size <= 0:
                    raise ResourceLimitError('RESOURCE_RESULT_LIMIT', source_id=source_id, limit=result_limit)
                buf, read = c.create_string_buffer(size), w.DWORD()
                checked(self.k.ReadFile(self.reader, buf, size, c.byref(read), None))
                output.extend(buf.raw[:read.value])
                if expected is None and len(output) >= 4:
                    expected = int.from_bytes(output[:4], 'big')
                    if expected > result_limit:
                        raise ResourceLimitError('RESOURCE_RESULT_LIMIT', source_id=source_id,
                                                 limit=result_limit, observed=expected)
                if expected is not None and len(output) > expected + 4:
                    raise ExecutionError('EXECUTION_PROTOCOL_ERROR', 'Trailing output')
            elif self.active() == 0:
                code = w.DWORD()
                checked(self.k.GetExitCodeProcess(self.process, c.byref(code)))
                if code.value or expected is None or len(output) != expected + 4:
                    raise ExecutionError('EXECUTION_WORKER_FAILED', f'exit={code.value}; incomplete result')
                limits = ExtendedLimit()
                checked(self.k.QueryInformationJobObject(self.job, 9, c.byref(limits), c.sizeof(limits), None))
                self.metrics = {'peak_job_commit_bytes': limits.peak_job,
                                'peak_process_commit_bytes': limits.peak_process,
                                'observed_peak_working_set_bytes': self.memory_peaks(),
                                'launcher_pid': self.pid}
                return bytes(output[4:])
            else:
                time.sleep(min(.005, max(0, deadline-time.monotonic())))

    def close(self):
        started = time.monotonic()
        clean = True
        writer_alive = False
        try:
            self.cancel_write.set()
            if self.job:
                self.memory_peaks()  # retain handles to current descendants until exit
                checked(self.k.TerminateJobObject(self.job, 1))
                while self.active():
                    if time.monotonic()-started > 1:
                        clean = False
                        break
                    time.sleep(.005)
                for handle, _ in self.monitored.values():
                    remaining = max(0, int((started + 1 - time.monotonic()) * 1000))
                    if self.k.WaitForSingleObject(handle, remaining) != 0:
                        clean = False
            if self.write_thread:
                # Cancel the actual synchronous Windows write, not merely the
                # Python thread. Recheck to cover the cancel/start-write race.
                until = time.monotonic() + 1
                while self.write_thread.is_alive() and time.monotonic() < until:
                    tid = self.write_thread.native_id
                    handle = self.k.OpenThread(0x0001, False, tid) if tid else None
                    if handle:
                        try:
                            self.k.CancelSynchronousIo(handle)
                        finally:
                            self.k.CloseHandle(handle)
                    self.write_thread.join(timeout=.01)
                writer_alive = self.write_thread.is_alive()
                clean = clean and not writer_alive
        except OSError:
            clean = False
        finally:
            writer_alive = self.write_thread is not None and self.write_thread.is_alive()
            for handle in self.handles[:]:
                # Closing a handle under a still-running WriteFile is unsafe.
                # Quarantine it and fail the service closed if cancellation fails.
                if not (handle == self.writer and writer_alive):
                    self.close_handle(handle)
            self.job = None
        if not clean:
            raise ExecutionError('EXECUTION_CLEANUP_FAILED', 'Job or pipe writer did not stop')
