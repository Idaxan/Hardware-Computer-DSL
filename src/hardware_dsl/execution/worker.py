"""Private single-request worker, always launched under a Windows job by the service."""
import ctypes as c
import json
import os
import struct
import sys
import time

from lark import UnexpectedInput
from hardware_dsl.lexer.literals import LexicalIssue
from hardware_dsl.parser import HardwareDSLParser
from hardware_dsl.parser.diagnostics import DSLParseError, ParserAmbiguityError, ParserResourceError
from .diagnostics import ResourceLimitError
from .policy import DEFAULT_POLICY
from .preflight import raw_limits, token_limits, structural_limits, ast_limits
from .protocol import encode_ast, encode_json


def peak_working_set():
    class Counters(c.Structure):
        _fields_ = [('cb', c.c_ulong), ('faults', c.c_ulong)] + [
            (n, c.c_size_t) for n in ('peak', 'working', 'qpp', 'qp', 'qpnp', 'qnp', 'page', 'peakpage')]
    k = c.WinDLL('kernel32', use_last_error=True)
    k.GetCurrentProcess.restype = c.c_void_p
    p = c.WinDLL('psapi', use_last_error=True)
    p.GetProcessMemoryInfo.argtypes = (c.c_void_p, c.POINTER(Counters), c.c_ulong)
    value = Counters()
    value.cb = c.sizeof(value)
    if not p.GetProcessMemoryInfo(k.GetCurrentProcess(), c.byref(value), value.cb):
        raise c.WinError(c.get_last_error())
    return value.peak


def run(text, source_id):
    started = time.monotonic()
    try:
        raw_limits(text, source_id)
        parser_started = time.monotonic()
        parser = HardwareDSLParser()
        try:
            tokens = list(token_limits(parser._parser.lex(text), source_id))
        except (LexicalIssue, UnexpectedInput):
            # Preserve the parser's earlier syntax failure and deferred lookahead order.
            tokens = None
        if tokens is not None:
            structural_limits(tokens, source_id)
        ast = parser.parse_program(text, source_id=source_id)
        parse_seconds = time.monotonic() - parser_started
        ast_limits(ast, source_id)
        result = {'kind': 'ok', 'ast': encode_ast(ast), 'parse_seconds': parse_seconds}
    except DSLParseError as exc:
        d = exc.diagnostic
        result = {'kind': 'syntax', 'code': d.code, 'message': d.message,
                  'span': [d.span.start.offset, d.span.end.offset],
                  'unexpected': d.unexpected, 'expected': list(d.expected)}
    except ResourceLimitError as exc:
        result = {'kind': 'resource', 'code': exc.code, 'limit': exc.limit, 'observed': exc.observed,
                  'span': None if exc.span is None else [exc.span.start.offset, exc.span.end.offset]}
    except ParserAmbiguityError as exc:
        result = {'kind': 'ambiguity', 'span': [exc.span.start.offset, exc.span.end.offset],
                  'alternatives': list(exc.alternatives)}
    except ParserResourceError as exc:
        result = {'kind': 'interpreter_resource', 'message': str(exc)}
    except MemoryError:
        result = {'kind': 'allocation_failure', 'message': 'Allocation failed; OS cap cause unconfirmed'}
    result.update(version=1, worker_pid=os.getpid(), worker_seconds=time.monotonic()-started,
                  peak_working_set_bytes=peak_working_set())
    return result


def read_exact(stream, length):
    output = bytearray()
    while len(output) < length:
        chunk = stream.read(length-len(output))
        if not chunk:
            raise ValueError('Incomplete request')
        output.extend(chunk)
    return bytes(output)


def main():
    # Binary mode prevents Windows CRLF translation in the transport.
    import msvcrt
    msvcrt.setmode(sys.stdin.fileno(), os.O_BINARY)
    msvcrt.setmode(sys.stdout.fileno(), os.O_BINARY)
    source_length, id_length = struct.unpack('!II', read_exact(sys.stdin.buffer, 8))
    if source_length > DEFAULT_POLICY.source_bytes or id_length > DEFAULT_POLICY.source_id_bytes:
        raise ValueError('Request exceeds transport envelope')
    source_id = read_exact(sys.stdin.buffer, id_length).decode('utf-8')
    text = read_exact(sys.stdin.buffer, source_length).decode('utf-8', errors='surrogatepass')
    result = run(text, source_id)
    try:
        data = encode_json(result, source_id)
        # Include serialization in the self-reported OS high-water mark.
        result['peak_working_set_bytes'] = peak_working_set()
        del data
        data = encode_json(result, source_id)
    except ResourceLimitError as exc:
        data = encode_json({'version': 1, 'kind': 'resource', 'code': exc.code,
                            'limit': exc.limit, 'observed': exc.observed, 'span': None}, source_id)
    sys.stdout.buffer.write(struct.pack('!I', len(data)) + data)
    sys.stdout.buffer.flush()


if __name__ == '__main__':
    main()
