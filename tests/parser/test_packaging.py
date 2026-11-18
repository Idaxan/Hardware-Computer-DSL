from importlib.resources import files
from hardware_dsl.parser import HardwareDSLParser, parse_program


def test_packaged_grammar():
    grammar=files('hardware_dsl.parser').joinpath('phase3.lark').read_text(encoding='utf-8')
    assert 'program: declaration*' in grammar
    assert parse_program('',source_id='packaged').declarations == ()


def test_explicit_earley_and_stateless_reuse():
    parser=HardwareDSLParser()
    assert parser._parser.options.parser == 'earley'
    assert parser._parser.options.ambiguity == 'explicit'
    a=parser.parse_program('Desktop "A" {}',source_id='a')
    b=parser.parse_program('Laptop "B" {}',source_id='b')
    assert a.declarations[0].name.value == 'A' and b.declarations[0].name.value == 'B'
    assert a.span.source_id == 'a' and b.span.source_id == 'b'
