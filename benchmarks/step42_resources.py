"""Isolated Step 4.2 resource probes; stdlib only, no production limits changed.

Run with the interpreter to measure, from an installed project environment:
    python benchmarks/step42_resources.py --output results.json
Each cold/warm sample uses a fresh subprocess. Timeouts and memory ceilings are
benchmark guardrails, not DSL grammar restrictions. Windows working-set metrics
include interpreter/imports/input/AST, unlike Python-only allocation tracing.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time


CASES = {
    "components": (100, 1000, 10000),
    "array": (100, 1000, 10000),
    "nested_array": (30, 100, 300),
    "parentheses": (30, 100, 300),
    "comment": (10000, 100000, 1000000),
    "string": (10000, 100000, 1000000),
    "missing_delimiter": (100, 1000, 10000),
    "unterminated_comment": (10000, 100000, 1000000),
}


def source_for(family: str, size: int) -> str:
    if family in ("components", "missing_delimiter"):
        text = 'Desktop "Large" {' + ''.join(f'CPU C{i} {{TDP: 120 W}}' for i in range(size))
        return text + ('}' if family == 'components' else '')
    if family == "array":
        value = '[' + ','.join('1' for _ in range(size)) + ']'
    elif family == "nested_array":
        value = '[' * size + '1' + ']' * size
    elif family == "parentheses":
        return 'Ruleset R {require ' + '(' * size + 'true' + ')' * size + ' else "x"}'
    elif family == "comment":
        return '/*' + 'x' * size + '*/Desktop "D" {}'
    elif family == "unterminated_comment":
        return '/*' + 'x' * size
    elif family == "string":
        value = '"' + 'x' * size + '"'
    else:
        raise ValueError(family)
    return 'Desktop "D" { CPU A { X: ' + value + ' } }'


class WindowsMemory:
    """Read process working set; close only handles owned by this helper."""

    class Counters(ctypes.Structure):
        _fields_ = [('cb', ctypes.c_ulong), ('PageFaultCount', ctypes.c_ulong)] + [
            (name, ctypes.c_size_t) for name in (
                'PeakWorkingSetSize', 'WorkingSetSize', 'QuotaPeakPagedPoolUsage',
                'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage',
                'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage')]

    def __init__(self, pid: int):
        self.kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        self.psapi = ctypes.WinDLL('psapi', use_last_error=True)
        self.kernel.OpenProcess.argtypes = (ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong)
        self.kernel.OpenProcess.restype = ctypes.c_void_p
        self.kernel.CloseHandle.argtypes = (ctypes.c_void_p,)
        self.kernel.CloseHandle.restype = ctypes.c_int
        self.psapi.GetProcessMemoryInfo.argtypes = (ctypes.c_void_p, ctypes.POINTER(self.Counters), ctypes.c_ulong)
        self.psapi.GetProcessMemoryInfo.restype = ctypes.c_int
        self.kernel.TerminateProcess.argtypes = (ctypes.c_void_p, ctypes.c_uint)
        self.kernel.TerminateProcess.restype = ctypes.c_int
        self.handle = self.kernel.OpenProcess(0x0400 | 0x0010 | 0x0001, False, pid)
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())

    def peak(self) -> int:
        counters = self.Counters()
        counters.cb = ctypes.sizeof(counters)
        if not self.psapi.GetProcessMemoryInfo(self.handle, ctypes.byref(counters), counters.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        return counters.PeakWorkingSetSize

    def close(self):
        if self.handle:
            self.kernel.CloseHandle(self.handle)
            self.handle = None

    def terminate(self):
        if not self.kernel.TerminateProcess(self.handle, 1):
            raise ctypes.WinError(ctypes.get_last_error())


def worker(family: str, size: int, mode: str) -> dict:
    from importlib.metadata import version
    from hardware_dsl.parser import HardwareDSLParser, DSLParseError, ParserResourceError

    source = source_for(family, size)
    parser = None
    if mode == 'warm':
        parser = HardwareDSLParser()
        parser.parse_program('', source_id='warmup')
    started = time.perf_counter()
    code = None
    try:
        if parser is None:
            parser = HardwareDSLParser()
        result = parser.parse_program(source, source_id=f'benchmark:{family}:{size}')
        status = 'ok'
        assert result.span.end.offset == len(source)
    except DSLParseError as exc:
        status, code = 'syntax_error', exc.diagnostic.code
    except ParserResourceError as exc:
        status, code = 'resource_error', str(exc)
    elapsed = time.perf_counter() - started
    peak = None
    if os.name == 'nt':
        memory = WindowsMemory(os.getpid())
        try:
            peak = memory.peak()
        finally:
            memory.close()
    expected = 'syntax_error' if family in ('missing_delimiter', 'unterminated_comment') else 'ok'
    return dict(family=family, size=size, mode=mode, worker_pid=os.getpid(), input_characters=len(source),
                status=status, diagnostic=code, expected_status=expected,
                matches_expected=status == expected, parse_seconds=elapsed,
                peak_working_set_bytes=peak, python=sys.version, lark=version('lark'))


def sample(family: str, size: int, mode: str, timeout: float, memory_mib: int) -> dict:
    started = time.perf_counter()
    scratch = tempfile.TemporaryDirectory(prefix='hardware-dsl-benchmark-')
    pid_file = Path(scratch.name) / 'worker.pid'
    process = subprocess.Popen([sys.executable, '-I', str(Path(__file__).resolve()),
                                '--worker', family, str(size), mode, '--pid-file', str(pid_file)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    memory = None
    peak = 0
    reason = None
    try:
        while process.poll() is None:
            # Windows venv python.exe can be a redirector process. Monitor and
            # terminate the actual interpreter, not just its launcher.
            if memory is None and os.name == 'nt' and pid_file.exists():
                worker_pid = pid_file.read_text(encoding='ascii').strip()
                if worker_pid:
                    try:
                        memory = WindowsMemory(int(worker_pid))
                    except OSError:
                        if process.poll() is None:
                            raise
            if memory:
                peak = max(peak, memory.peak())
                if peak > memory_mib * 1024 * 1024:
                    reason = 'memory_limit'
            if time.perf_counter() - started > timeout:
                reason = reason or 'timeout'
            if reason:
                if memory:
                    memory.terminate()
                process.kill()
                break
            time.sleep(0.05)
        stdout, stderr = process.communicate(timeout=5)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        if memory:
            memory.close()
        scratch.cleanup()
    wall = time.perf_counter() - started
    if reason or process.returncode:
        return dict(family=family, size=size, mode=mode, status=reason or 'crash',
                    worker_wall_seconds=wall, peak_working_set_bytes=peak or None,
                    stderr=stderr[-2000:], returncode=process.returncode, matches_expected=False)
    record = json.loads(stdout)
    record['worker_wall_seconds'] = wall
    record['sampled_peak_working_set_bytes'] = peak or None
    record['launcher_pid'] = process.pid
    if record['peak_working_set_bytes'] and record['peak_working_set_bytes'] > memory_mib * 1024 * 1024:
        record['completed_status'] = record['status']
        record['status'] = 'memory_budget_exceeded'
        record['matches_expected'] = False
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', nargs=3, metavar=('FAMILY', 'SIZE', 'MODE'))
    parser.add_argument('--pid-file', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--timeout', type=float, default=30)
    parser.add_argument('--memory-mib', type=int, default=512)
    args = parser.parse_args()
    if args.worker:
        if args.pid_file:
            args.pid_file.write_text(str(os.getpid()), encoding='ascii')
        family, size, mode = args.worker
        print(json.dumps(worker(family, int(size), mode)))
        return
    if args.output is None or args.timeout <= 0 or args.memory_mib <= 0:
        parser.error('Provide --output and positive timeout/memory limits')
    report = dict(platform=platform.platform(), executable=sys.executable, python=sys.version,
                  timeout_seconds=args.timeout, memory_limit_mib=args.memory_mib,
                  memory_metric='Windows peak working set' if os.name == 'nt' else 'unavailable',
                  samples_per_case=1, results=[])
    for family, sizes in CASES.items():
        for size in sizes:
            for mode in ('cold', 'warm'):
                record = sample(family, size, mode, args.timeout, args.memory_mib)
                report['results'].append(record)
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
                print(f'{family} {size} {mode}: {record["status"]}', flush=True)


if __name__ == '__main__':
    main()
