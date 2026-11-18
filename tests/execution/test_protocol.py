from dataclasses import replace
import json
import pytest

from hardware_dsl.parser import parse_program
from hardware_dsl.execution.protocol import encode_ast, decode_ast, encode_json, decode_result
from hardware_dsl.execution.policy import DEFAULT_POLICY as P
from hardware_dsl.execution.diagnostics import ExecutionError, ResourceLimitError


@pytest.mark.parametrize('text', [
    '', 'Desktop "D" {}',
    'Desktop "D" {CPU C {X: -1.25 W Y: [true, false, null, {a: "\u00e9"}]}}',
    'Ruleset R {require -(a.b + 1) >= 2 else "x"} Desktop "D" {Constraints {apply R}}',
    'Desktop "D" {Config C {O {Components: [{Category: "CPU"}]}}}',
])
def test_roundtrip(text):
    ast = parse_program(text, source_id='file')
    wire = json.loads(encode_json(encode_ast(ast), 'file'))
    assert decode_ast(wire, text, 'file') == ast


def test_deep_flat_expression_without_recursive_encoding():
    text = 'Ruleset R {require '+'+'.join(['1']*1200)+' else "x"}'
    ast = parse_program(text, source_id='x')
    result = decode_ast(json.loads(encode_json(encode_ast(ast), 'x')), text, 'x')
    expr = result.declarations[0].requirements[0].expression
    count = 0
    while hasattr(expr, 'left'):
        count += 1
        expr = expr.left
    assert count == 1199


@pytest.mark.parametrize('mutation', [
    lambda p: p.update(root=-1),
    lambda p: p['nodes'][-1].update(tag='__import__'),
    lambda p: p['nodes'][-1].update(extra=1),
    lambda p: p['nodes'][-1].update(span=[0,99999]),
    lambda p: p['nodes'][-1].update(span=[True,1]),
    lambda p: p['nodes'][-1].update(declarations=[{'ref':len(p['nodes'])-1}]),
    lambda p: p['nodes'][-1].update(declarations=[]),
    lambda p: p['nodes'][0].update(value=3),
])
def test_reject_malformed_records(mutation):
    payload = encode_ast(parse_program('Desktop "D" {}', source_id='x'))
    mutation(payload)
    with pytest.raises(ExecutionError, match='EXECUTION_PROTOCOL_ERROR'):
        decode_ast(payload, 'Desktop "D" {}', 'x')


def test_result_size_boundary():
    assert encode_json('xx', 'x', replace(P, result_bytes=4)) == b'"xx"'
    with pytest.raises(ResourceLimitError, match='RESULT'):
        encode_json('xxx', 'x', replace(P, result_bytes=4))


@pytest.mark.parametrize('data', [
    b'{}', b'[]', b'{"version":1,"version":1}',
    b'{"version":true,"kind":"allocation_failure","message":"x"}',
    b'{"version":1,"kind":"allocation_failure","message":null}',
    b'{"version":1,"kind":"allocation_failure","message":"x","worker_seconds":NaN}',
    b'{"version":1,"kind":"allocation_failure","message":"x","extra":1}',
    b'['*2000+b']'*2000,
])
def test_bad_outcome(data):
    with pytest.raises(ExecutionError, match='PROTOCOL'):
        decode_result(data)
