"""Additional Step 4.2 review cases, separate from frozen Step 4.1 tests."""
import pytest
from hardware_dsl.parser import DSLParseError, parse_program


@pytest.mark.parametrize('gap', [' ', '\t', '\n', '\r\n', '/*:*/', '//: \n'])
def test_keyword_prefix_and_unit_named_property(gap, properties):
    p = properties('inside: 1' + gap + 'W' + gap + ': 2')
    assert [x.name.text for x in p] == ['inside', 'W']
    assert all(x.value.unit is None for x in p)


@pytest.mark.parametrize('raw', [r'"\\"', r'"a\"b"', r'"\u0000"', r'"\uDBFF\uDFFF"'])
def test_escape_boundaries(raw, properties):
    assert properties('A: ' + raw)[0].value.lexeme == raw


@pytest.mark.parametrize('source', ['/*/**/*/', 'Desktop "D" {} /* trailing',
    'Desktop "D" { CPU A { X: "ends\\', 'Desktop "D" { CPU A { X: 1_000 } }'])
def test_malformed_boundaries(source):
    with pytest.raises(DSLParseError):
        parse_program(source, source_id='review')


def test_later_lexical_error_does_not_mask_reserved_name():
    with pytest.raises(DSLParseError) as exc:
        parse_program('Ruleset true @', source_id='review')
    assert exc.value.diagnostic.code == 'SYN_UNEXPECTED_TOKEN'
    assert exc.value.diagnostic.unexpected == 'true'


def test_nonnested_comment_closes_at_first_marker():
    program = parse_program('/* outer /* inner */ Desktop "D" {}', source_id='review')
    assert program.declarations[0].name.value == 'D'
