from decimal import Decimal
import sys
import pytest
from hardware_dsl.ast import nodes as ast
from hardware_dsl.parser import DSLParseError, ParserResourceError, parse_program


@pytest.mark.parametrize("raw,value", [
    ('""', ''), ('"café"', 'café'), (r'"\"\\\/"', '"\\/'),
    (r'"\b\f\n\r\t"', '\b\f\n\r\t'), (r'"\u0041"', 'A'),
    (r'"\uD83D\uDE00"', '\U0001f600'), ('"// /* text */"', '// /* text */'),
])
def test_strings(raw, value, properties):
    literal = properties('A: ' + raw)[0].value
    assert literal.value == value
    assert literal.lexeme == raw


@pytest.mark.parametrize("raw", [r'"\q"', r'"\u12"', r'"\uXX00"', r'"\uD800"',
    r'"\uDC00"', '"line\nbreak"', '"\x00"'])
def test_bad_strings(raw, properties):
    with pytest.raises(DSLParseError) as error:
        properties('A: ' + raw)
    assert error.value.diagnostic.code.startswith("LEX_")


@pytest.mark.parametrize("raw,value", [("0", 0), ("001", 1), ("1.200", Decimal("1.200")),
    ("+5", 5), ("-5", -5), ("-0.00", Decimal("-0.00"))])
def test_numbers(raw, value, properties):
    number = properties('A: ' + raw)[0].value
    assert number.value == value and number.lexeme == raw
    assert type(number.value) is type(value)
    if isinstance(value, Decimal):
        assert number.value.as_tuple() == value.as_tuple()


@pytest.mark.parametrize("raw", ["- 5", "-/*c*/5", "--5", ".5", "5.", "1e3", "120W", "1.2.3"])
def test_invalid_numbers(raw, properties):
    with pytest.raises(DSLParseError):
        properties('A: ' + raw)


@pytest.mark.parametrize("raw", ["- 5", "--5", "+-5", "-/*c*/5"])
def test_expression_signs(raw, expression):
    assert isinstance(expression(raw), ast.UnaryExpression)


@pytest.mark.parametrize("source", ["// end", "/* multiline\ncomment */", " \t\r\n\f", "/* /* */"])
def test_trivia_only(source):
    assert parse_program(source, source_id="trivia").declarations == ()


@pytest.mark.parametrize("source,code", [('"abc', "LEX_UNTERMINATED_STRING"),
    ('/* abc', "LEX_UNTERMINATED_COMMENT"), ('\ufeff', "LEX_INVALID_CHARACTER"),
    ('\u00a0', "LEX_INVALID_CHARACTER"), ('\v', "LEX_INVALID_CHARACTER")])
def test_lexical_failures(source, code):
    with pytest.raises(DSLParseError) as error:
        parse_program(source, source_id="bad")
    assert error.value.diagnostic.code == code


def test_integer_resource_limit_is_not_syntax(properties):
    limit = sys.get_int_max_str_digits()
    if not limit:
        pytest.skip("Interpreter integer conversion limit disabled")
    with pytest.raises(ParserResourceError):
        properties('A: ' + '9' * (limit + 1))
