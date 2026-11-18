import pytest
from hardware_dsl.lexer.tokens import KEYWORDS
from hardware_dsl.ast.nodes import ConfigurationGroup
from hardware_dsl.parser import DSLParseError, HardwareDSLParser, parse_program


TEMPLATES = [
    'Desktop "D" { %s Main {} }', 'Desktop "D" { CPU %s {} }',
    'Desktop "D" { CPU Main { %s: 1 } }', 'Desktop "D" { Config %s {} }',
    'Desktop "D" { Config G { %s {} } }', 'Ruleset %s {}',
    'Desktop "D" { Constraints { apply %s } }',
    'Ruleset R { require %s.Socket == "X" else "x" }',
    'Ruleset R { require Main.%s == "X" else "x" }',
    'Ruleset R { require Main.Spec.%s == "X" else "x" }',
    'Desktop "D" { CPU Main { A: {%s: 1} } }',
    'Desktop "D" { CPU Main { A: 1 %s } }',
]


@pytest.mark.parametrize("word", KEYWORDS)
@pytest.mark.parametrize("template", TEMPLATES)
def test_reserved_identifier_positions(word, template):
    if word == "Config" and template == TEMPLATES[0]:
        # This source is a legitimate Config declaration, not a category use.
        model = parse_program(template % word, source_id="reserved.dsl").declarations[0]
        assert isinstance(model.items[0], ConfigurationGroup)
        return
    with pytest.raises(DSLParseError):
        parse_program(template % word, source_id="reserved.dsl")


@pytest.mark.parametrize("word", KEYWORDS)
def test_keyword_controls(word, properties):
    for identifier in (word + "X", word.swapcase()):
        p = properties(identifier + ': "' + word + '"')[0]
        assert p.name.text == identifier and p.value.value == word
    p = properties('A: {"' + word + '": 1}')[0]
    assert p.value.entries[0].key.value == word


@pytest.mark.parametrize("name", ["CPU", "FutureAccelerator", "ModelRef", "Components",
    "Quantity", "Category", "Specifications", "minSelections", "maxSelections",
    "PriceDelta", "and", "or", "not", "W"])
def test_nonkeywords(name, properties):
    assert properties(name + ': 1')[0].name.text == name


def test_exact_token_stream():
    parser = HardwareDSLParser()
    tokens = list(parser._parser.lex('DesktopX true trueValue X /* : */ : 120 W'))
    assert [t.type for t in tokens] == ["IDENTIFIER", "TRUE", "IDENTIFIER",
                                       "PROPERTY_NAME", "COLON", "UNSIGNED_NUMBER", "IDENTIFIER"]
    assert tokens[3].start_pos == 24
