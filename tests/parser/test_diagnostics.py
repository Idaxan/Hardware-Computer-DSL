from dataclasses import fields
import pytest
from hardware_dsl.ast.nodes import Node
from hardware_dsl.parser import DSLParseError, parse_program
from hardware_dsl.parser import HardwareDSLParser, ParserAmbiguityError
from hardware_dsl.parser.locations import SourceMap


@pytest.mark.parametrize("source,code,start,end", [
    ('Desktop "D" {', 'SYN_UNEXPECTED_EOF', 13,13),
    ('@', 'LEX_INVALID_CHARACTER', 0,1),
    ('/*abc', 'LEX_UNTERMINATED_COMMENT', 0,5),
    ('"abc', 'LEX_UNTERMINATED_STRING', 0,4),
])
def test_errors(source,code,start,end):
    with pytest.raises(DSLParseError) as caught:
        parse_program(source, source_id='bad.dsl')
    error=caught.value.diagnostic
    assert error.code == code
    assert (error.span.start.offset,error.span.end.offset) == (start,end)
    assert error.span.source_id == 'bad.dsl'
    if code == 'SYN_UNEXPECTED_EOF':
        assert '}' in error.expected


@pytest.mark.parametrize("ending", ['\n','\r\n','\r'])
def test_source_coordinates(ending):
    text='// café'+ending+'\tDesktop "😀" {}'
    program=parse_program(text,source_id='unicode')
    model=program.declarations[0]
    assert model.span.start.line == 2 and model.span.start.column == 2
    assert model.name.span.start.offset == text.index('"')
    assert model.name.span.end.offset-model.name.span.start.offset == 3
    assert program.span.end.offset == len(text)


def test_exact_spans_and_child_containment():
    text='Desktop "D" { CPU A { TDP: -120 W } Constraints { require -(A.TDP+1 W) < 0 else "x" } }'
    root=parse_program(text,source_id='spans')
    assert text[root.declarations[0].name.span.start.offset:root.declarations[0].name.span.end.offset] == '"D"'
    value=root.declarations[0].items[0].properties[0].value
    assert text[value.span.start.offset:value.span.end.offset] == '-120 W'
    stack=[root]
    while stack:
        node=stack.pop()
        for f in fields(node):
            value=getattr(node,f.name)
            children=value if isinstance(value,tuple) else (value,)
            for child in children:
                if isinstance(child,Node):
                    assert node.span.start.offset <= child.span.start.offset <= child.span.end.offset <= node.span.end.offset
                    stack.append(child)


def test_empty_and_comment_programs():
    for text in ('','/*comment*/'):
        span=parse_program(text,source_id='empty').span
        assert (span.start.offset,span.end.offset) == (0,len(text))


def test_argument_contracts():
    with pytest.raises(TypeError):
        parse_program(b'',source_id='bad')
    with pytest.raises(ValueError):
        parse_program('',source_id='')
    with pytest.raises(ValueError):
        SourceMap('', 's').position(1)


def test_lookahead_does_not_hide_earlier_syntax_error():
    with pytest.raises(DSLParseError) as error:
        parse_program('Desktop 123 @', source_id='first')
    assert error.value.diagnostic.code == 'SYN_UNEXPECTED_TOKEN'
    assert error.value.diagnostic.unexpected == '123'


def test_value_sign_error_before_later_syntax_error():
    with pytest.raises(DSLParseError) as error:
        parse_program('Desktop "D" { CPU A { X: - 5 Y } }', source_id='first')
    assert error.value.diagnostic.code == 'LEX_INVALID_NUMBER'


def test_ambiguity_is_not_silently_resolved():
    from lark import Lark
    parser = HardwareDSLParser()
    parser._parser = Lark('start: a | b\na: "x"\nb: "x"', parser='earley', ambiguity='explicit')
    with pytest.raises(ParserAmbiguityError) as error:
        parser.parse_program('x', source_id='ambiguity')
    assert len(error.value.alternatives) == 2
