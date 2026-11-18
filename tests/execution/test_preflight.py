from dataclasses import replace
import pytest

from hardware_dsl.execution.policy import DEFAULT_POLICY as P
from hardware_dsl.execution.diagnostics import ResourceLimitError
from hardware_dsl.execution.preflight import bounded_utf8, raw_limits, token_limits, structural_limits, ast_limits
from hardware_dsl.parser import HardwareDSLParser, parse_program
from hardware_dsl.parser import DSLParseError


@pytest.fixture(scope='module')
def parser():
    return HardwareDSLParser()


def check(text, parser, policy=P):
    bounded_utf8(text, 'test', policy)
    raw_limits(text, 'test', policy)
    ts = list(token_limits(parser._parser.lex(text), 'test', policy))
    structural_limits(ts, 'test', policy)


@pytest.mark.parametrize('size', [131072, 131073])
def test_source_boundary(size):
    if size == P.source_bytes:
        assert len(bounded_utf8(' ' * size, 'x')) == size
    else:
        with pytest.raises(ResourceLimitError, match='RESOURCE_SOURCE_LIMIT'):
            bounded_utf8(' ' * size, 'x')


def test_utf8_source_counts_bytes():
    assert len(bounded_utf8('\u00e9'*65536, 'x')) == P.source_bytes
    with pytest.raises(ResourceLimitError):
        bounded_utf8('\u00e9'*65536+'a', 'x')


def test_encoding_failure_is_not_source_size_error():
    with pytest.raises(DSLParseError):
        bounded_utf8('\ud800'+' '*131072, 'x')


@pytest.mark.parametrize('kind,make,limit', [
    ('STRING', lambda n: '"'+'x'*(n-2)+'"', P.string_bytes),
    ('STRING', lambda n: '"'+'x'*(n-1), P.string_bytes),
    ('COMMENT', lambda n: '/*'+'x'*(n-4)+'*/', P.comment_bytes),
    ('COMMENT', lambda n: '/*'+'x'*(n-2), P.comment_bytes),
    ('COMMENT', lambda n: '//'+'x'*(n-2)+'\r\n', P.comment_bytes),
    ('IDENTIFIER', lambda n: 'a'*n, P.identifier_chars),
    ('NUMBER', lambda n: '-'+'1'*(n//2)+'.'+'2'*(n-n//2), P.number_digits),
])
def test_raw_boundaries(kind, make, limit):
    raw_limits(make(limit), 'x')
    with pytest.raises(ResourceLimitError, match='RESOURCE_'+kind+'_LIMIT'):
        raw_limits(make(limit+1), 'x')


def test_string_escapes_unicode_and_comment_markers():
    raw_limits('"\\\"/*'+'\u00e9'*10+'"', 'x', replace(P, string_bytes=26))
    with pytest.raises(ResourceLimitError, match='STRING'):
        raw_limits('"\\\"/*'+'\u00e9'*10+'"', 'x', replace(P, string_bytes=25))
    raw_limits('// "'+'x'*100, 'x', replace(P, string_bytes=3))


@pytest.mark.parametrize('dimension,make,limit', [
    ('TOKEN', lambda n: 'true '*n, P.tokens),
    ('DEPTH', lambda n: '['*n+'0'+']'*n, P.depth),
    ('UNARY', lambda n: 'require '+'- '*n+'1', P.unary),
    ('PATH', lambda n: '.'.join(['a']*n), P.path_segments),
])
def test_token_boundaries(parser, dimension, make, limit):
    list(token_limits(parser._parser.lex(make(limit)), 'x'))
    with pytest.raises(ResourceLimitError, match='RESOURCE_'+dimension+'_LIMIT'):
        list(token_limits(parser._parser.lex(make(limit+1)), 'x'))


@pytest.mark.parametrize('make', [
    lambda n: 'Desktop "D" {}'*n,
    lambda n: 'Desktop "D" {'+'CPU C {}'*n+'}',
    lambda n: 'Desktop "D" {CPU C {'+'X: 1 '*n+'}}',
    lambda n: 'Desktop "D" {Config C {'+'X: 1 '*n+'}}',
    lambda n: 'Desktop "D" {Config C {'+'Option {}'*n+'}}',
    lambda n: 'Desktop "D" {Config C {O {'+'X: 1 '*n+'}}}',
    lambda n: 'Ruleset R {'+'require true else "x" '*n+'}',
    lambda n: 'Desktop "D" {Constraints {'+'apply R '*n+'}}',
    lambda n: 'Desktop "D" {CPU C {X: ['+','.join(['1']*n)+']}}',
    lambda n: 'Desktop "D" {CPU C {X: {'+','.join(['a: 1']*n)+'}}}',
])
def test_item_boundaries(parser, make):
    check(make(1000), parser)
    with pytest.raises(ResourceLimitError, match='RESOURCE_ITEM_LIMIT'):
        check(make(1001), parser)


@pytest.mark.parametrize('text', [
    'Desktop "D" {CPU C {X: 1 W Y: 2 V}}',
    'Desktop "D" {Config C {minSelections: 1 O {Components: [{Category: "CPU", Specifications: {X: [1,2]}}]}}}',
    'Desktop "D" {Constraints {apply R} Constraints {apply R}}',
    'Ruleset R {require -1--2+3*4 == 18 else "{}[]"}',
    'Desktop "D" {CPU C {X: "\\\"/*[" /* { */ Y: [1, {a: 2}]}}',
    'Ruleset R {require '+'+'.join(['1']*1200)+' else "x"}',
])
def test_valid_differential(parser, text):
    check(text, parser)
    ast_limits(parse_program(text, source_id='x'), 'x')


def test_ast_postcheck_independent():
    ast = parse_program('Desktop "D" {CPU C {X: [1,2]}}', source_id='x')
    with pytest.raises(ResourceLimitError, match='ITEM'):
        ast_limits(ast, 'x', replace(P, items=1))
