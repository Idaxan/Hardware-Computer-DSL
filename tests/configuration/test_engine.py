from decimal import Decimal
from pathlib import Path
import json
import pytest

from hardware_dsl.parser import parse_program
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.domain.type_profile import load_type_profile
from hardware_dsl.domain.types import SchemaRegistry, PropertySpec, BOOLEAN
from hardware_dsl.validation.resolution import resolve_program
from hardware_dsl.validation.program_types import validate_program_types
from hardware_dsl.validation.references import resolve_reference
from hardware_dsl.configuration.engine import materialize_configuration
from hardware_dsl.configuration.references import active_views
from hardware_dsl.configuration.completion import CompletionProfile, CapabilityRequirement, CapabilityAlternative, load_completion_profiles

FIXTURES = Path(__file__).parents[1] / 'fixtures'


@pytest.fixture(scope='module')
def environment():
    schemas, units = load_type_profile(FIXTURES / 'types/demo_profile.json')
    # Explicit test-only graphics flag; do not change the earlier illustrative profile.
    categories = {key: dict(value) for key, value in schemas.categories.items()}
    categories['CPU']['IntegratedGraphics'] = PropertySpec(type=BOOLEAN)
    return JsonCatalogRepository.from_file(FIXTURES / 'catalog/demo_catalog.json'), SchemaRegistry(categories), units


def prepare(text, environment):
    repo, schemas, units = environment
    program = parse_program(text, source_id='configuration.dsl')
    typed = validate_program_types(resolve_program(program, repo), schemas, units)
    return typed


def build(body, environment, selections=None, **kwargs):
    typed = prepare('Desktop "D" {'+body+'}', environment)
    return materialize_configuration(typed, 'D', selections or {}, units=environment[2], **kwargs)


def reference(text):
    return parse_program('Ruleset R {require '+text+' else "x"}', source_id='ref').declarations[0].requirements[0].expression


def test_all_modes_quantities_prices_and_immutability(environment):
    text = '''Desktop "D" {
      CPU Main {ModelRef: "cpu-demo"}
      Config Upgrade {minSelections: 2 maxSelections: 2
        Inline {Category: "Accelerator" Specifications: {Lanes: 8} PriceDelta: 10}
        Bundle {Components: [
          {ModelRef: "ram-demo", Quantity: 2, InstancePrefix: "RAM"},
          {Category: "GPU", Specifications: {TDP: 0.1 kW}, Instance: "Graphics"}
        ] PriceDelta: 25}
      }
    }'''
    typed = prepare(text, environment)
    assert not typed.has_errors
    result = materialize_configuration(typed, 'D', {'Upgrade': ['Bundle', 'Inline']}, units=environment[2])
    assert not result.has_errors
    config = result.configuration
    assert [i.name for i in config.instances] == ['Main', 'Upgrade_Inline', 'RAM_1', 'RAM_2', 'Graphics']
    assert [o.option for o in config.selected] == ['Inline', 'Bundle']  # declaration order
    assert [o.price_delta for o in config.selected] == [Decimal(10), Decimal(25)]
    assert config.instances[1].catalog_model_id is None
    assert config.instances[2].catalog_model_id == 'ram-demo'
    assert config.instances[2] is not config.instances[3]
    assert config.instances[-1].properties['TDP'].value.value == 100
    assert all('PriceDelta' not in i.properties for i in config.instances)
    assert environment[0].get_model('cpu-demo').specifications['TDP']['value'] == 120
    assert typed.resolution.program.declarations[0].items[0].properties[0].value.value == 'cpu-demo'
    with pytest.raises(TypeError):
        config.instances[0].properties['Socket'] = None
    assert not config.constraints_evaluated


def test_fallback_series_and_explicit_instance(environment):
    result = build('''RAM Fixed {ModelRef: "ram-demo" Quantity: 2}
    Config C {minSelections: 2 maxSelections: 2
      O {ModelRef: "ram-demo" Quantity: 2}
      B {Components: [{ModelRef: "cpu-demo"}, {ModelRef: "ram-demo"}]}}
    GPU Original {TDP: 10 W Instance: "Renamed"}''', environment, {'C': ['O', 'B']})
    assert not result.has_errors
    assert [i.name for i in result.configuration.instances] == [
        'Fixed_1', 'Fixed_2', 'C_O_1', 'C_O_2', 'C_B_1', 'C_B_2', 'Renamed']


@pytest.mark.parametrize('body,selections,code', [
    ('Config C {O {ModelRef: "cpu-demo"}}', {}, 'CONFIG_SELECTION_COUNT'),
    ('Config C {O {ModelRef: "cpu-demo"}}', {'Unknown': []}, 'CONFIG_UNKNOWN_GROUP'),
    ('Config C {O {ModelRef: "cpu-demo"}}', {'C': ['Missing']}, 'CONFIG_UNKNOWN_OPTION'),
    ('Config C {O {ModelRef: "cpu-demo"}}', {'C': ['O', 'O']}, 'CONFIG_DUPLICATE_SELECTION'),
    ('Config C {O {ModelRef: "cpu-demo"}}', {'C': 'O'}, 'CONFIG_SELECTION_SHAPE'),
    ('Config C {minSelections: 0 maxSelections: 2 O {ModelRef: "cpu-demo"}}', {}, 'CONFIG_SELECTION_BOUNDS'),
    ('Config C {minSelections: 0 maxSelections: 0}', {}, 'CONFIG_EMPTY_GROUP'),
    ('Config C {O {}}', {'C': ['O']}, 'CONFIG_OPTION_MODE'),
    ('Config C {O {Category: "CPU"}}', {'C': ['O']}, 'CONFIG_OPTION_MODE'),
    ('Config C {O {ModelRef: "cpu-demo" Category: "CPU"}}', {'C': ['O']}, 'CONFIG_OPTION_MODE'),
    ('Config C {O {Components: []}}', {'C': ['O']}, 'CONFIG_EMPTY_BUNDLE'),
    ('Config C {O {Components: [{ModelRef: "cpu-demo"}] Quantity: 2}}', {'C': ['O']}, 'CONFIG_BUNDLE_METADATA'),
    ('Config C {O {Components: [{Components: [{ModelRef: "cpu-demo"}]}]}}', {'C': ['O']}, 'CONFIG_OPTION_MODE'),
    ('CPU C {Quantity: 0}', {}, 'CONFIG_QUANTITY'),
    ('CPU C {Quantity: -1}', {}, 'CONFIG_QUANTITY'),
    ('CPU C {Quantity: 2 Instance: "Named"}', {}, 'CONFIG_INSTANCE_NAME'),
    ('CPU C {Instance: "A" InstancePrefix: "B"}', {}, 'CONFIG_INSTANCE_NAME'),
    ('CPU C {Instance: "bad-name"}', {}, 'CONFIG_INSTANCE_NAME'),
    ('CPU C {InstancePrefix: "Ruleset"}', {}, 'CONFIG_INSTANCE_NAME'),
    ('CPU C {} Config G {O {ModelRef: "cpu-demo" Instance: "C"}}', {'G': ['O']}, 'CONFIG_INSTANCE_COLLISION'),
    ('Config G {minSelections: 2 maxSelections: 2 A {ModelRef: "cpu-demo" Instance: "X"} B {ModelRef: "ram-demo" Instance: "X"}}', {'G': ['A', 'B']}, 'CONFIG_INSTANCE_COLLISION'),
])
def test_invalid_configurations(body, selections, code, environment):
    result = build(body, environment, selections)
    assert result.has_errors and result.configuration is None
    assert code in [d.code for d in result.diagnostics]


def test_invalid_unselected_option_and_optional_selection(environment):
    result = build('Config C {minSelections: 0 maxSelections: 0 O {ModelRef: "cpu-demo" Quantity: 0}}', environment)
    assert any(d.code == 'CONFIG_QUANTITY' for d in result.diagnostics)
    valid = build('Config C {minSelections: 0 maxSelections: 1 O {ModelRef: "cpu-demo"}}', environment)
    assert not valid.has_errors and valid.configuration.instances == ()


def test_expansion_budget_before_instantiation(environment):
    assert not build('RAM R {ModelRef: "ram-demo" Quantity: 2}', environment, max_instances=2).has_errors
    result = build('RAM R {ModelRef: "ram-demo" Quantity: 999999999999999999999999}', environment, max_instances=2)
    assert result.configuration is None and result.diagnostics[0].code == 'CONFIG_INSTANCE_LIMIT'


def test_actual_instance_references_and_repeated_requirements(environment):
    text = '''Ruleset R {require CPU.TDP > 0 W else "x"}
    Desktop "D" {Config Choice {O {ModelRef: "cpu-demo" Instance: "Main"}}
      Constraints {apply R require Main.Specifications.Socket == "ExampleSocket" else "x"}
      Constraints {apply R require false else "not evaluated"}
    }'''
    result = materialize_configuration(prepare(text, environment), 'D', {'Choice': ['O']}, units=environment[2])
    assert not result.has_errors
    config = result.configuration
    assert len(config.requirements) == 4
    assert config.requirements[0] is config.requirements[2]
    assert not config.constraints_evaluated  # false is typed, never evaluated here
    assert resolve_reference(reference('CPU.Socket'), active_views(config.instances)).value == 'ExampleSocket'


@pytest.mark.parametrize('body,code', [
    ('CPU A {TDP: 1 W} CPU B {TDP: 2 W} Constraints {require CPU.TDP > 0 W else "x"}', 'RES_AMBIGUOUS_INSTANCE'),
    ('CPU A {} Constraints {require Missing.TDP > 0 W else "x"}', 'RES_UNKNOWN_INSTANCE'),
    ('CPU A {TDP: 1 W} Constraints {require A.TDP + 100 > 0 W else "x"}', 'TYPE_EXPRESSION'),
    ('CPU A {ModelRef: "cpu-demo"} Constraints {require A.TDP.value > 0 else "x"}', 'RES_PROPERTY_PATH'),
])
def test_active_reference_errors(body, code, environment):
    result = build(body, environment)
    assert result.configuration is None
    assert code in [d.code for d in result.diagnostics]


def test_completion_states_and_graphics_alternatives(environment):
    profile = CompletionProfile(name='test-only', model_type='Desktop', minimum_counts={'CPU': 1},
        capabilities=(CapabilityRequirement(name='graphics', alternatives=(
            CapabilityAlternative(category='GPU'),
            CapabilityAlternative(category='CPU', property_path=('IntegratedGraphics',))),),))
    missing = build('CPU C {}', environment, mode='complete')
    assert missing.diagnostics[0].code == 'CONFIG_COMPLETION_PROFILE_MISSING'
    draft = build('CPU C {}', environment, profile=profile)
    assert not draft.has_errors and draft.configuration.completion.status == 'incomplete'
    incomplete = build('CPU C {}', environment, profile=profile, mode='complete')
    assert incomplete.diagnostics[0].code == 'CONFIG_COMPLETION_INCOMPLETE'
    for body in ('CPU C {IntegratedGraphics: true}', 'CPU C {} GPU G {TDP: 10 W}'):
        completed = build(body, environment, profile=profile, mode='complete')
        assert not completed.has_errors and completed.configuration.completion.status == 'satisfied'
        assert not completed.configuration.constraints_evaluated
    false_flag = build('CPU C {IntegratedGraphics: false}', environment, profile=profile, mode='complete')
    assert false_flag.has_errors
    no_cpu = build('GPU G {TDP: 1 W}', environment, profile=profile, mode='complete')
    assert no_cpu.has_errors


def test_profile_loader_and_missing_server_profile(environment, tmp_path):
    profiles = load_completion_profiles(FIXTURES / 'configuration/illustrative_completion_profiles.json')
    assert {p.model_type for p in profiles.values()} == {'Desktop', 'Laptop'}
    typed = prepare('Server "S" {}', environment)
    assert materialize_configuration(typed, 'S', {}, units=environment[2], mode='complete').has_errors
    mismatch = materialize_configuration(typed, 'S', {}, units=environment[2], profile=profiles['illustrative-desktop'])
    assert mismatch.diagnostics[0].code == 'CONFIG_COMPLETION_PROFILE_MISMATCH'
    data = json.loads((FIXTURES / 'configuration/illustrative_completion_profiles.json').read_text())
    data['profiles'][0]['minimum_counts']['CPU'] = True
    path = tmp_path / 'bad.json'
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        load_completion_profiles(path)
    with pytest.raises(ValueError):
        CompletionProfile(name=123, model_type='Desktop', minimum_counts={})


def test_prerequisites_and_unknown_computer(environment):
    typed = prepare('Desktop "D" {CPU C {CoreCount: true}}', environment)
    assert materialize_configuration(typed, 'D', {}, units=environment[2]).diagnostics[0].code == 'CONFIG_TYPING_REQUIRED'
    typed = prepare('Desktop "D" {}', environment)
    assert materialize_configuration(typed, 'Missing', {}, units=environment[2]).diagnostics[0].code == 'CONFIG_UNKNOWN_COMPUTER'
