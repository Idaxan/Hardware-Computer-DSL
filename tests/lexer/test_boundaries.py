import pytest
from hardware_dsl.parser import DSLParseError, parse_program


@pytest.mark.parametrize("gap", [" ", "\n", "\r\n", "\r", "/* gap */", "// gap\n"])
def test_unit_property_boundary(gap, properties):
    p = properties('CoreCount: 8' + gap + 'TDP: 120 W')
    assert [v.name.text for v in p] == ["CoreCount", "TDP"]
    assert p[0].value.unit is None and p[1].value.unit.text == "W"


@pytest.mark.parametrize("body,names,units", [
    ('X: 8 W: 120', ['X', 'W'], [None, None]),
    ('X: 8 W Y: 9', ['X', 'Y'], ['W', None]),
    ('X: 8 MysteryUnit', ['X'], ['MysteryUnit']),
    ('X: 8 /* : */ W /* gap */ : 9', ['X', 'W'], [None, None]),
    ('X: 120/*gap*/W', ['X'], ['W']),
])
def test_boundary_variants(body, names, units, properties):
    p = properties(body)
    assert [v.name.text for v in p] == names
    assert [v.value.unit.text if v.value.unit else None for v in p] == units


@pytest.mark.parametrize("body,unit", [('minSelections: 1 Basic {}', None), ('P: 1 W Basic {}', 'W')])
def test_option_after_number(body, unit):
    group = parse_program('Desktop "D" { Config G { ' + body + ' } }', source_id="options").declarations[0].items[0]
    assert group.items[1].name.text == "Basic"
    assert (group.items[0].value.unit.text if group.items[0].value.unit else None) == unit


@pytest.mark.parametrize("body", ['A: {X: 8 Y: 9}', 'X: 8 true: 9', 'X: 8 W Extra'])
def test_boundaries_do_not_repair_syntax(body, properties):
    with pytest.raises(DSLParseError):
        properties(body)


def test_string_colon_and_nested_units(properties):
    p = properties('X: 8 Y: "W: 9" A: [8 W, 9] O: {K: 8 W, B: 9}')
    assert p[1].value.value == "W: 9"
    assert p[2].value.items[0].unit.text == "W"
    assert p[3].value.entries[0].value.unit.text == "W"
