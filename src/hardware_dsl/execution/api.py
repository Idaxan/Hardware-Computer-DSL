"""Opt-in bounded parser service. Existing in-process parsing is unchanged."""
import struct
import sys
import threading
import time

from hardware_dsl.ast.nodes import Program
from hardware_dsl.parser.diagnostics import DSLParseError, SyntaxDiagnostic, ParserAmbiguityError, ParserResourceError
from hardware_dsl.parser.locations import SourceMap
from .diagnostics import ExecutionError, ResourceLimitError
from .policy import DEFAULT_POLICY
from .preflight import bounded_utf8, ast_limits
from .protocol import decode_ast, decode_result
from .windows_job import WindowsJob

_admission = threading.Lock()
_cleanup_failed = False


def _execute(text, source_id):
    """Internal result plus metrics for verification; no configurable public bypass."""
    global _cleanup_failed
    if not _admission.acquire(blocking=False):
        raise ResourceLimitError('RESOURCE_BUSY', source_id=source_id, limit=1)
    started = time.monotonic()
    policy = DEFAULT_POLICY
    deadline = started + policy.seconds
    job = None
    metrics = {}
    try:
        if _cleanup_failed:
            raise ExecutionError('EXECUTION_CLEANUP_FAILED', 'Restart this service after cleanup failure')
        if not isinstance(text, str):
            raise TypeError('text must be str')
        if not isinstance(source_id, str) or not source_id:
            raise ValueError('source_id must be a nonempty string')
        if len(source_id) > policy.source_id_bytes:
            raise ValueError('source_id exceeds 4096 UTF-8 bytes')
        metadata = source_id.encode('utf-8')
        if len(metadata) > policy.source_id_bytes:
            raise ValueError('source_id exceeds 4096 UTF-8 bytes')
        source_bytes = bounded_utf8(text, source_id)
        request = struct.pack('!II', len(source_bytes), len(metadata)) + metadata + source_bytes
        if time.monotonic() >= deadline:
            raise ResourceLimitError('RESOURCE_TIME_LIMIT', source_id=source_id, limit=policy.seconds)
        try:
            job = WindowsJob([sys.executable, '-I', '-m', 'hardware_dsl.execution.worker'], policy.memory_bytes)
        except ExecutionError as exc:
            if exc.code == 'EXECUTION_CLEANUP_FAILED':
                _cleanup_failed = True
            raise
        except OSError as exc:
            raise ExecutionError('EXECUTION_UNAVAILABLE', str(exc)) from exc
        payload = job.exchange(request, deadline, policy.result_bytes, source_id)
        metrics.update(job.metrics)
        try:
            result = decode_result(payload)
            source = SourceMap(text, source_id)
            kind = result['kind']
            if kind == 'ok':
                ast = decode_ast(result['ast'], text, source_id)
                ast_limits(ast, source_id)
                metrics.update({k: result[k] for k in ('parse_seconds', 'worker_seconds',
                                'peak_working_set_bytes', 'worker_pid')})
            elif kind == 'syntax':
                raise DSLParseError(SyntaxDiagnostic(code=result['code'], message=result['message'],
                    span=source.span(*result['span']), unexpected=result['unexpected'], expected=tuple(result['expected'])))
            elif kind == 'resource':
                raise ResourceLimitError(result['code'], source_id=source_id, limit=result['limit'],
                    observed=result['observed'], span=None if result['span'] is None else source.span(*result['span']))
            elif kind == 'ambiguity':
                raise ParserAmbiguityError(source.span(*result['span']), tuple(result['alternatives']))
            elif kind == 'interpreter_resource':
                raise ParserResourceError(result['message'])
            elif kind == 'allocation_failure':
                raise ExecutionError('EXECUTION_ALLOCATION_FAILED', result['message'])
            else:
                raise ValueError('Unknown outcome')
        except (ValueError, TypeError, KeyError, RecursionError) as exc:
            raise ExecutionError('EXECUTION_PROTOCOL_ERROR', str(exc)) from exc
    finally:
        try:
            cleanup_start = time.monotonic()
            if job is not None:
                job.close()
            metrics['cleanup_seconds'] = time.monotonic()-cleanup_start
        except ExecutionError:
            _cleanup_failed = True
            raise
        finally:
            _admission.release()
    metrics['end_to_end_seconds'] = time.monotonic()-started
    if time.monotonic() >= deadline:
        raise ResourceLimitError('RESOURCE_TIME_LIMIT', source_id=source_id, limit=policy.seconds,
                                 observed=metrics['end_to_end_seconds'])
    return ast, metrics


def parse_program_bounded(text: str, *, source_id: str) -> Program:
    """Parse under the approved Windows resource profile, or fail without fallback."""
    return _execute(text, source_id)[0]
