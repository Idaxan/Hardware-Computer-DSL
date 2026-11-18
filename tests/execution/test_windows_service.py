import os
import sys
import time
from pathlib import Path
import pytest

from hardware_dsl.execution import parse_program_bounded, ExecutionError, ResourceLimitError
from hardware_dsl.execution import api
from hardware_dsl.execution.windows_job import WindowsJob
from hardware_dsl.parser import parse_program, DSLParseError

pytestmark = pytest.mark.skipif(os.name != 'nt', reason='Windows job enforcement integration')


@pytest.mark.parametrize('text', [
    '', 'Desktop "D" {GPU G {X: 1 W Y: [1,2]}}',
    'Desktop "D" {Constraints {apply R} Constraints {apply R}}',
    'Ruleset R {require -1+2*3 == 5 else "x"}',
])
def test_bounded_equals_existing_ast(text):
    ast, metrics = api._execute(text, 'same')
    assert ast == parse_program(text, source_id='same')
    assert metrics['peak_job_commit_bytes'] <= 512*1024*1024
    assert metrics['end_to_end_seconds'] < 10
    assert metrics['worker_pid'] > 0


@pytest.mark.parametrize('text', ['Desktop "D" {', 'false @', 'Desktop "\\q" {}', 'Desktop "\ud800" {}'])
def test_preserve_syntax_diagnostic(text):
    with pytest.raises(DSLParseError) as expected:
        parse_program(text, source_id='same')
    with pytest.raises(DSLParseError) as actual:
        parse_program_bounded(text, source_id='same')
    assert actual.value.diagnostic == expected.value.diagnostic


def test_source_and_metadata_limits_before_launch(monkeypatch):
    monkeypatch.setattr(api, 'WindowsJob', lambda *args: pytest.fail('Unexpected launch'))
    with pytest.raises(ResourceLimitError, match='SOURCE'):
        parse_program_bounded(' '*131073, source_id='x')
    with pytest.raises(ValueError, match='source_id'):
        parse_program_bounded('', source_id='x'*4097)


def test_busy():
    api._admission.acquire()
    try:
        with pytest.raises(ResourceLimitError, match='BUSY'):
            parse_program_bounded('', source_id='x')
    finally:
        api._admission.release()


def test_launch_failure_no_fallback(monkeypatch):
    def fail(*args):
        raise OSError('assignment failed')
    monkeypatch.setattr(api, 'WindowsJob', fail)
    with pytest.raises(ExecutionError, match='UNAVAILABLE'):
        parse_program_bounded('', source_id='x')
    assert not api._admission.locked()


def test_real_timeout_kills_job_and_unblocks_writer():
    job = WindowsJob([sys.executable, '-I', '-c', 'import time; time.sleep(60)'], 512*1024*1024)
    try:
        with pytest.raises(ResourceLimitError, match='TIME'):
            job.exchange(b'x'*131072, time.monotonic()+.2, 100, 'timeout')
    finally:
        job.close()
    assert not job.handles
    assert not job.write_thread.is_alive()


def test_real_job_memory_denies_allocation():
    # Catch the actual allocator failure and report evidence, not an inferred crash.
    code = """import sys, struct
try:
    value = bytearray(600*1024*1024)
    result = b'UNEXPECTED'
except MemoryError:
    result = b'ALLOCATION_DENIED'
sys.stdout.buffer.write(struct.pack('!I', len(result))+result)
sys.stdout.buffer.flush()
"""
    job = WindowsJob([sys.executable, '-I', '-c', code], 512*1024*1024)
    try:
        assert job.exchange(b'', time.monotonic()+10, 100, 'memory') == b'ALLOCATION_DENIED'
        assert job.metrics['peak_job_commit_bytes'] <= 512*1024*1024
    finally:
        job.close()


@pytest.mark.parametrize('code,error', [
    ('import os; os._exit(7)', 'WORKER_FAILED'),
    ('import sys; sys.stdout.buffer.write((1000).to_bytes(4,"big")); sys.stdout.buffer.flush()', 'RESULT_LIMIT'),
    ('import sys; sys.stdout.buffer.write(b"\\x00\\x00\\x00\\x01ab"); sys.stdout.buffer.flush()', 'PROTOCOL_ERROR'),
])
def test_worker_failure_and_bad_frames(code, error):
    job = WindowsJob([sys.executable, '-I', '-c', code], 512*1024*1024)
    try:
        with pytest.raises((ExecutionError, ResourceLimitError), match=error):
            job.exchange(b'', time.monotonic()+10, 100, 'bad')
    finally:
        job.close()


def test_resource_diagnostic_from_worker():
    with pytest.raises(ResourceLimitError, match='STRING') as error:
        parse_program_bounded('Desktop "'+'x'*16384+'" {}', source_id='x')
    assert error.value.span is not None


def test_migrated_fixture():
    path = Path('tests/fixtures/migrated/titan_workstation_pro.dsl')
    text = path.read_text(encoding='utf-8')
    assert parse_program_bounded(text, source_id=str(path)) == parse_program(text, source_id=str(path))


def test_descendants_are_contained_and_terminated():
    code = 'import subprocess, sys, time; subprocess.Popen([sys.executable,"-c","import time; time.sleep(60)"]); time.sleep(60)'
    job = WindowsJob([sys.executable, '-I', '-c', code], 512*1024*1024)
    try:
        until = time.monotonic()+8
        while len(job.pids()) < 3 and time.monotonic() < until:
            time.sleep(.02)
        assert len(job.pids()) >= 3  # launcher, interpreter and descendant
        handles = [job.k.OpenProcess(0x100000, False, pid) for pid in job.pids()]
    finally:
        job.close()
    try:
        assert all(handle and job.k.WaitForSingleObject(handle, 0) == 0 for handle in handles)
    finally:
        for handle in handles:
            if handle:
                job.k.CloseHandle(handle)


def test_direct_interpreter_job():
    code = 'import sys; sys.stdout.buffer.write(b"\\x00\\x00\\x00\\x02ok"); sys.stdout.buffer.flush()'
    job = WindowsJob([sys._base_executable, '-I', '-c', code], 512*1024*1024)
    try:
        assert job.exchange(b'', time.monotonic()+10, 100, 'direct') == b'ok'
    finally:
        job.close()


def test_cancellation_closes_job(monkeypatch):
    actual = api.WindowsJob
    seen = []
    class CancelledJob(actual):
        def exchange(self, *args):
            seen.append(self)
            raise KeyboardInterrupt
    monkeypatch.setattr(api, 'WindowsJob', CancelledJob)
    with pytest.raises(KeyboardInterrupt):
        parse_program_bounded('', source_id='x')
    assert not seen[0].handles
    assert not api._admission.locked()


def test_cleanup_failure_prevents_new_requests(monkeypatch):
    class FakeJob:
        def __init__(self, *args):
            pass
        def exchange(self, *args):
            raise KeyboardInterrupt
        def close(self):
            raise ExecutionError('EXECUTION_CLEANUP_FAILED', 'injected')
    monkeypatch.setattr(api, 'WindowsJob', FakeJob)
    monkeypatch.setattr(api, '_cleanup_failed', False)
    with pytest.raises(ExecutionError, match='CLEANUP_FAILED'):
        parse_program_bounded('', source_id='x')
    with pytest.raises(ExecutionError, match='CLEANUP_FAILED'):
        parse_program_bounded('', source_id='x')


def test_assignment_failure_terminates_suspended_process(monkeypatch):
    import hardware_dsl.execution.windows_job as backend
    real = backend.kernel()
    spawned = []
    class Proxy:
        def __getattr__(self, name):
            if name == 'AssignProcessToJobObject':
                return lambda job, process: 0
            if name == 'CreateProcessW':
                def launch(*args):
                    ok = real.CreateProcessW(*args)
                    if ok:
                        spawned.append(args[-1]._obj.pid)
                    return ok
                return launch
            return getattr(real, name)
    monkeypatch.setattr(backend, 'kernel', lambda: Proxy())
    with pytest.raises(OSError):
        backend.WindowsJob([sys.executable, '-I', '-c', 'import time; time.sleep(60)'], 512*1024*1024)
    assert spawned
    handle = real.OpenProcess(0x100000, False, spawned[0])
    if handle:
        try:
            assert real.WaitForSingleObject(handle, 1000) == 0
        finally:
            real.CloseHandle(handle)
