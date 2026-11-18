from pathlib import Path
from decimal import Decimal
from hardware_dsl.ast import nodes as ast
from hardware_dsl.parser import parse_program


def test_values_duplicates_and_configuration(properties):
    p = properties('A: "x" A: 1 B: 1.25 C: true D: false E: null F: {"true": 1, K: 2, K: 3}')
    assert [type(v.value) for v in p[:6]] == [ast.StringLiteral, ast.NumberLiteral,
        ast.NumberLiteral, ast.BooleanLiteral, ast.BooleanLiteral, ast.NullLiteral]
    assert p[2].value.value == Decimal('1.25')
    assert [v.name.text for v in p[:2]] == ['A','A']
    assert [type(e.key) for e in p[-1].value.entries] == [ast.StringLiteral, ast.Identifier, ast.Identifier]


def test_option_modes_and_metadata():
    source = '''Desktop "D" { Config Choices {
      minSelections: 1
      Catalog {ModelRef: "missing" Quantity: 0}
      Bundle {Components: [{ModelRef: "ram-1", Quantity: 2, InstancePrefix: "RAM"}]}
      Inline {Category: "CPU" Specifications: {Socket: "AM5", TDP: 120 W} PriceDelta: 40}
      maxSelections: 2
    }}'''
    group = parse_program(source, source_id='options').declarations[0].items[0]
    assert [i.name.text for i in group.items] == ['minSelections','Catalog','Bundle','Inline','maxSelections']
    bundle = group.items[2].properties[0].value.items[0]
    assert [e.key.text for e in bundle.entries] == ['ModelRef','Quantity','InstancePrefix']
    assert group.items[3].properties[1].value.entries[1].value.unit.text == 'W'


def test_multiple_constraints_forward_and_duplicate_apply():
    source = '''Desktop "D" {
      Constraints {apply R apply R}
      CPU Main {}
      Constraints {}
      Config G {}
      Constraints {require Main.Specifications.TDP < 1 W else "x"}
    } Ruleset R {require true else "x"}'''
    program = parse_program(source, source_id='v4')
    model, ruleset = program.declarations
    assert [type(i) for i in model.items] == [ast.ConstraintsBlock,ast.ComponentDeclaration,
        ast.ConstraintsBlock,ast.ConfigurationGroup,ast.ConstraintsBlock]
    assert len(model.items[0].items) == 2 and model.items[2].items == ()
    assert ruleset.name.text == 'R'
    ref = model.items[4].items[0].expression.left
    assert [p.text for p in ref.parts] == ['Main','Specifications','TDP']


def test_migrated_workstation():
    path = Path(__file__).resolve().parents[1] / 'fixtures/migrated/titan_workstation_pro.dsl'
    program = parse_program(path.read_text(encoding='utf-8'), source_id=path.name)
    ruleset, model = program.declarations
    assert model.name.value == 'Titan_Workstation_Pro'
    groups = [i for i in model.items if isinstance(i,ast.ConfigurationGroup)]
    assert [g.name.text for g in groups] == ['CPU','Motherboard','GPU']
    assert sum(len(g.items) for g in groups) == 6
    for group in groups:
        for option in group.items:
            assert [p.name.text for p in option.properties] == ['Category','Specifications','PriceDelta']
    assert ruleset.requirements[0].expression.right.expression.right.unit.text == 'W'
    assert len(model.items[-1].items) == 4
