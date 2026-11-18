"""Deterministic failure-injection tests; real OS tests live separately."""
import json
import pytest

from hardware_dsl.execution import api
from hardware_dsl.execution.diagnostics import ResourceLimitError, ExecutionError
from hardware_dsl.execution.protocol import encode_ast
from hardware_dsl.parser import parse_program


@pytest.mark.parametrize('phase', ['preparation', 'launch', 'delivery', 'decode', 'cleanup'])
def test_deadline_covers_each_phase(monkeypatch, phase):
    clock = [0.0]
    closed = []
    envelope = {'version': 1, 'kind': 'ok', 'ast': encode_ast(parse_program('', source_id='x')),
                'worker_pid': 1, 'worker_seconds': 0.0, 'peak_working_set_bytes': 1, 'parse_seconds': 0.0}
    payload = json.dumps(envelope).encode()
    monkeypatch.setattr(api.time, 'monotonic', lambda: clock[0])
    original_encode, original_decode = api.bounded_utf8, api.decode_ast
    def encode(*args):
        result = original_encode(*args)
        if phase == 'preparation':
            clock[0] = 11
        return result
    def decode(*args):
        result = original_decode(*args)
        if phase == 'decode':
            clock[0] = 11
        return result
    class FakeJob:
        metrics = {}
        def __init__(self, *args):
            assert phase != 'preparation'
            if phase == 'launch':
                clock[0] = 11
        def exchange(self, request, deadline, *args):
            if phase == 'delivery':
                clock[0] = 11
            if clock[0] >= deadline:
                raise ResourceLimitError('RESOURCE_TIME_LIMIT', source_id='x', limit=10)
            return payload
        def close(self):
            closed.append(True)
            if phase == 'cleanup':
                clock[0] = 11
    monkeypatch.setattr(api, 'WindowsJob', FakeJob)
    monkeypatch.setattr(api, 'bounded_utf8', encode)
    monkeypatch.setattr(api, 'decode_ast', decode)
    with pytest.raises(ResourceLimitError, match='TIME_LIMIT'):
        api.parse_program_bounded('', source_id='x')
    assert bool(closed) == (phase != 'preparation')
    assert not api._admission.locked()


def test_backend_unavailable_never_falls_back(monkeypatch):
    def unavailable(*args):
        raise ExecutionError('EXECUTION_UNAVAILABLE', 'unsupported platform')
    monkeypatch.setattr(api, 'WindowsJob', unavailable)
    with pytest.raises(ExecutionError, match='UNAVAILABLE'):
        api.parse_program_bounded('', source_id='x')


@pytest.mark.parametrize('source_id', ['x'*4097, '\u00e9'*2049, '\ud800'])
def test_metadata_invalid_before_launch(monkeypatch, source_id):
    monkeypatch.setattr(api, 'WindowsJob', lambda *args: pytest.fail('must not launch'))
    with pytest.raises(ValueError):
        api.parse_program_bounded('', source_id=source_id)
