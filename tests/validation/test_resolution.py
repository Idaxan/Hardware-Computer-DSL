from pathlib import Path
import pytest

from hardware_dsl.parser import parse_program
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.validation.resolution import resolve_program, ResolutionError
from hardware_dsl.validation.references import ActiveInstanceView, resolve_reference


@pytest.fixture
def repo():
    return JsonCatalogRepository.from_file(Path(__file__).parents[1] / 'fixtures/catalog/demo_catalog.json')


def resolve(text, repo):
    return resolve_program(parse_program(text, source_id='resolution.dsl'), repo)


def reference(path):
    return parse_program(f'Ruleset R {{require {path} else "x"}}', source_id='reference.dsl').declarations[0].requirements[0].expression


def test_forward_rulesets_all_blocks_and_deferred_aliases(repo):
    result = resolve('''Desktop "D" {
        Constraints {apply Later require Main.Socket == "ExampleSocket" else "x"}
        CPU Main {ModelRef: "cpu-demo"}
        Constraints {apply Later}
    } Ruleset Later {require CPU.TDP > 0 W else "x"}''', repo)
    assert not result.has_errors
    assert len(result.catalogs) == 1
    assert len(result.rulesets) == 2
    assert result.rulesets[0].ruleset is result.rulesets[1].ruleset
    assert len(result.deferred) == 2
    assert result.catalogs[0].declaration is result.program.declarations[0].items[1]


def test_options_bundles_inline_and_metadata_locality(repo):
    text = '''Desktop "D" {
      Accelerator Local {Lanes: 4 Extra: {ModelRef: "not-a-reference"}}
      Config Choice {
        Catalog {ModelRef: "cpu-demo" PriceDelta: 10}
        Bundle {Components: [{ModelRef: "ram-demo", Quantity: 2, InstancePrefix: "R"}]}
        Inline {Category: "Accelerator" Specifications: {Lanes: 4, ModelRef: "ordinary-property"}}
      }
    }'''
    result = resolve(text, repo)
    assert not result.has_errors
    assert [b.model.id for b in result.catalogs] == ['cpu-demo', 'ram-demo']
    assert repo.get_model('Local') is None
    assert [b.category.name for b in result.categories] == ['Accelerator', 'Accelerator']


@pytest.mark.parametrize('text,code', [
    ('Desktop "D" {} Laptop "D" {}', 'RES_DUPLICATE_COMPUTER'),
    ('Ruleset R {} Ruleset R {}', 'RES_DUPLICATE_RULESET'),
    ('Desktop "D" {CPU C {} RAM C {}}', 'RES_DUPLICATE_COMPONENT'),
    ('Desktop "D" {Config C {} Config C {}}', 'RES_DUPLICATE_GROUP'),
    ('Desktop "D" {Config C {O {} O {}}}', 'RES_DUPLICATE_OPTION'),
    ('Desktop "D" {CPU C {X: 1 X: 2}}', 'RES_DUPLICATE_PROPERTY'),
    ('Desktop "D" {CPU C {X: {a: 1, "a": 2}}}', 'RES_DUPLICATE_PROPERTY'),
    ('Desktop "D" {CPU C {ModelRef: "missing"}}', 'RES_UNKNOWN_MODEL'),
    ('Desktop "D" {CPU C {ModelRef: 3}}', 'RES_MODEL_REF_STRING'),
    ('Desktop "D" {Alien C {}}', 'RES_UNKNOWN_CATEGORY'),
    ('Desktop "D" {RAM C {ModelRef: "cpu-demo"}}', 'RES_CATEGORY_MISMATCH'),
    ('Desktop "D" {CPU C {ModelRef: "cpu-demo" TDP: 99 W}}', 'RES_CATALOG_OVERRIDE'),
    ('Desktop "D" {CPU C {ModelRef: "cpu-demo" Specifications: {}}}', 'RES_CATALOG_OVERRIDE'),
    ('Desktop "D" {Constraints {apply Missing}}', 'RES_UNKNOWN_RULESET'),
    ('Ruleset R {} Desktop "D" {Constraints {apply R}} Ruleset R {}', 'RES_AMBIGUOUS_RULESET'),
    ('Desktop "D" {Config C {O {Components: 1}}}', 'RES_COMPONENTS_ARRAY'),
    ('Desktop "D" {Config C {O {Components: [1]}}}', 'RES_COMPONENT_OBJECT'),
])
def test_diagnostics(text, code, repo):
    result = resolve(text, repo)
    found = [d for d in result.diagnostics if d.code == code]
    assert found and found[0].span.source_id == 'resolution.dsl'
    if code.startswith('RES_DUPLICATE'):
        assert found[0].related
    if code == 'RES_AMBIGUOUS_RULESET':
        assert not result.rulesets


def test_separate_namespaces_and_no_implicit_typing(repo):
    result = resolve('''Ruleset Same {} Desktop "Same" {
        CPU X {Quantity: 0 TDP: 1 UnknownUnit}
        Config X {O {Category: "CPU" Specifications: {}}}
        Config Y {O {Category: "CPU" Specifications: {}}}
    } Laptop "Other" {CPU X {}}''', repo)
    assert not result.has_errors  # Selection/type checks are explicitly NOT this step.


def test_duplicate_model_refs_do_not_choose_first(repo):
    result = resolve('Desktop "D" {CPU C {ModelRef: "cpu-demo" ModelRef: "missing"}}', repo)
    assert result.has_errors and not result.catalogs


def test_active_named_category_and_nested_paths():
    data = {'Socket': 'S', 'Specifications': {'Socket': 'S'}}
    view = ActiveInstanceView(name='Main', category='CPU', properties=data)
    data['Specifications']['Socket'] = 'changed'
    assert resolve_reference(reference('Main.Socket'), [view]).value == 'S'
    assert resolve_reference(reference('CPU.Specifications.Socket'), [view]).value == 'S'
    named_category = ActiveInstanceView(name='CPU', category='CPU', properties={'Socket': 'S'})
    assert resolve_reference(reference('CPU.Socket'), [named_category]).instance is named_category


@pytest.mark.parametrize('path,instances,code', [
    ('CPU.Socket', [], 'RES_UNKNOWN_INSTANCE'),
    ('CPU.Socket', [ActiveInstanceView(name='A', category='CPU', properties={}), ActiveInstanceView(name='B', category='CPU', properties={})], 'RES_AMBIGUOUS_INSTANCE'),
    ('CPU.Socket', [ActiveInstanceView(name='CPU', category='GPU', properties={}), ActiveInstanceView(name='B', category='CPU', properties={})], 'RES_AMBIGUOUS_INSTANCE'),
    ('A.Socket', [ActiveInstanceView(name='A', category='CPU', properties={}), ActiveInstanceView(name='A', category='GPU', properties={})], 'RES_DUPLICATE_ACTIVE_INSTANCE'),
    ('A.Missing', [ActiveInstanceView(name='A', category='CPU', properties={})], 'RES_UNKNOWN_PROPERTY'),
    ('A.Socket.X', [ActiveInstanceView(name='A', category='CPU', properties={'Socket': 'S'})], 'RES_PROPERTY_PATH'),
])
def test_active_reference_errors(path, instances, code):
    with pytest.raises(ResolutionError) as error:
        resolve_reference(reference(path), instances)
    assert error.value.diagnostic.code == code


def test_nested_ast_property_resolution_and_ambiguity():
    component = parse_program('Desktop "D" {CPU C {X: {Socket: "S"} Y: {a: 1, a: 2}}}', source_id='x').declarations[0].items[0]
    view = ActiveInstanceView(name='C', category='CPU', properties={p.name.text: p.value for p in component.properties})
    assert resolve_reference(reference('C.X.Socket'), [view]).value.value == 'S'
    with pytest.raises(ResolutionError, match='RES_AMBIGUOUS_PROPERTY'):
        resolve_reference(reference('C.Y.a'), [view])
