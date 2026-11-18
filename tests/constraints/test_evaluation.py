from dataclasses import replace
from decimal import Decimal, localcontext
from pathlib import Path
import pytest

from hardware_dsl.parser import parse_program
from hardware_dsl.domain.type_profile import load_type_profile
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.validation.resolution import resolve_program
from hardware_dsl.validation.program_types import validate_program_types
from hardware_dsl.configuration.engine import materialize_configuration
from hardware_dsl.constraints.evaluator import evaluate_expression, QuantityValue
from hardware_dsl.constraints.engine import evaluate_constraints

FIXTURES = Path(__file__).parents[1] / 'fixtures'


@pytest.fixture(scope='module')
def environment():
    schemas, units = load_type_profile(FIXTURES / 'types/demo_profile.json')
    return JsonCatalogRepository.from_file(FIXTURES / 'catalog/demo_catalog.json'), schemas, units


def expression(text):
    return parse_program('Ruleset R {require '+text+' else "x"}', source_id='expression.dsl').declarations[0].requirements[0].expression


def prepare(text, environment, selections=None, name='D'):
    repo, schemas, units = environment
    typed = validate_program_types(resolve_program(parse_program(text, source_id='test.dsl'), repo), schemas, units)
    assert not typed.has_errors, typed.diagnostics
    result = materialize_configuration(typed, name, selections or {}, units=units)
    assert not result.has_errors, result.diagnostics
    return result.configuration, typed


@pytest.mark.parametrize('source,expected', [
    ('1 + 2 * 3', 7), ('(1 + 2) * 3', 9), ('10 - 3 - 2', 5), ('8 / 2 / 2', Decimal(2)),
    ('- - 2', 2), ('1.25 + 0.75', Decimal('2.00')), ('3 > 2', True), ('3 >= 3', True),
    ('2 < 3', True), ('3 <= 3', True), ('"a" != "b"', True), ('true == false', False),
    ('null == null', True), ('[1, 2.0] == [1.0, 2]', True), ('[1, 2] != [2, 1]', True),
    ('["DDR4", "DDR5"] contains "DDR5"', True), ('"DDR4" in ["DDR5"]', False),
    ('[] contains 1', False), ('[1 kW, 2 kW] contains 2000 W', True),
    ('[[1], [2]] == [[1.0], [2]]', True),
])
def test_values_and_operators(source, expected, environment):
    result = evaluate_expression(expression(source), (), units=environment[2])
    assert not result.has_errors and result.value == expected
    if type(expected) is bool:
        assert type(result.value) is bool


@pytest.mark.parametrize('source,expected', [
    ('1 kW + 250 W', Decimal(1250)), ('1 kW - 250 W', Decimal(750)),
    ('2 * 125 W', Decimal(250)), ('125 W * 2', Decimal(250)),
    ('1 kW / 4', Decimal(250)), ('-125 W', Decimal(-125)),
])
def test_measured_arithmetic(source, expected, environment):
    result = evaluate_expression(expression(source), (), units=environment[2])
    assert not result.has_errors
    assert result.value == QuantityValue(value=expected, dimension='power', unit='W')


def test_decimal_isolation_rounding_and_exact_integer(environment):
    with localcontext() as context:
        context.prec = 6
        flags = context.flags.copy()
        result = evaluate_expression(expression('1 / 3'), (), units=environment[2])
        assert context.prec == 6 and context.flags == flags
    assert result.rounded and len(result.value.as_tuple().digits) == 34
    number = int('9'*40)
    result = evaluate_expression(expression(str(number)+' + 1'), (), units=environment[2])
    assert result.value == number+1 and type(result.value) is int


def test_decimal_overflow_is_runtime_error(environment):
    repo = JsonCatalogRepository('''{"schema_version":1,"categories":[{"name":"CPU"}],
      "models":[{"id":"large","name":"Large number test","category":"CPU",
      "specifications":{"Price":1e999999}}]}''')
    config, _ = prepare('Desktop "D" {CPU Main {ModelRef: "large"}}', (repo, environment[1], environment[2]))
    result = evaluate_expression(expression('Main.Price * 10'), config.instances, units=environment[2])
    assert result.has_errors and result.diagnostics[0].code == 'EVAL_NUMERIC_RANGE'


def test_long_expression_uses_iterative_evaluation(environment):
    result = evaluate_expression(expression('+'.join(['1']*1100)), (), units=environment[2])
    assert not result.has_errors and result.value == 1100


@pytest.mark.parametrize('source,code', [
    ('1 / 0', 'EVAL_DIVISION_BY_ZERO'), ('1 W / 0', 'EVAL_DIVISION_BY_ZERO'),
    ('1 W + 100', 'TYPE_EXPRESSION'), ('1 W < 1 mm', 'TYPE_EXPRESSION'),
    ('1 Mystery', 'TYPE_UNKNOWN_UNIT'), ('Missing.TDP > 0 W', 'RES_UNKNOWN_INSTANCE'),
    ('true == 1', 'TYPE_EXPRESSION'), ('1 W / 2 W', 'TYPE_EXPRESSION'),
])
def test_errors_not_false(source, code, environment):
    result = evaluate_expression(expression(source), (), units=environment[2])
    assert result.has_errors and result.value is None
    assert result.diagnostics[0].code == code
    assert result.diagnostics[0].span.source_id == 'expression.dsl'


def test_require_boolean(environment):
    result = evaluate_expression(expression('1'), (), units=environment[2], require_boolean=True)
    assert result.diagnostics[0].code == 'TYPE_REQUIRE_BOOLEAN'


def test_normalized_references_and_nullable_data(environment):
    config, _ = prepare('Desktop "D" {CPU Main {TDP: 125 Label: null} Config Mem {O {ModelRef: "ram-demo"}}}',
                         environment, {'Mem':['O']})
    for source in ('Main.Specifications.TDP == 0.125 kW', 'CPU.Label == null', 'RAM.Capacity == 16 GB'):
        result = evaluate_expression(expression(source), config.instances, units=environment[2])
        assert not result.has_errors and result.value is True
    assert config.instances[0].properties['TDP'].value.inferred


def test_ambiguous_active_alias_is_error(environment):
    config, _ = prepare('Desktop "D" {CPU A {TDP: 1 W} CPU B {TDP: 2 W}}', environment)
    result = evaluate_expression(expression('CPU.TDP > 0 W'), config.instances, units=environment[2])
    assert result.diagnostics[0].code == 'RES_AMBIGUOUS_INSTANCE'


def test_conjunction_repeated_apply_and_continue_after_runtime_error(environment):
    text = '''Ruleset R {require false else "shared failure"}
    Desktop "D" {
      Constraints {apply R require 1 / 0 > 1 else "not a runtime diagnostic"}
      Constraints {require true else "unused" apply R require false else "local failure"}
    }'''
    config, typed = prepare(text, environment)
    report = evaluate_constraints(config, typed, units=environment[2])
    assert [o.status for o in report.outcomes] == ['failed', 'error', 'passed', 'failed', 'failed']
    assert [o.message for o in report.failures] == ['shared failure', 'shared failure', 'local failure']
    assert report.outcomes[1].message is None
    assert report.errors[0].code == 'EVAL_DIVISION_BY_ZERO'
    assert report.outcomes[0].application_span != report.outcomes[3].application_span
    assert report.outcomes[0].requirement is report.outcomes[3].requirement
    assert not report.passed
    assert not config.constraints_evaluated and report.configuration.constraints_evaluated
    assert report.configuration.completion.status == 'profile_missing'


def test_empty_ruleset_and_empty_requirement_list(environment):
    config, typed = prepare('Ruleset Empty {} Desktop "D" {Constraints {require true else "x" apply Empty}}', environment)
    report = evaluate_constraints(config, typed, units=environment[2])
    assert report.diagnostics[0].code == 'CONSTRAINT_EMPTY_RULESET'
    assert report.outcomes[0].status == 'passed' and not report.passed
    config, typed = prepare('Ruleset Unused {} Desktop "D" {}', environment)
    assert not evaluate_constraints(config, typed, units=environment[2]).passed
    config, typed = prepare('Desktop "D" {}', environment)
    report = evaluate_constraints(config, typed, units=environment[2])
    assert report.passed and report.outcomes == ()
    assert report.configuration.mode == 'draft'  # vacuous success is not completion


def test_provenance_and_no_mutation(environment):
    source = 'Desktop "D" {Constraints {require true else "x"}}'
    config, typed = prepare(source, environment)
    _, unrelated = prepare(source, environment)
    assert evaluate_constraints(config, unrelated, units=environment[2]).diagnostics[0].code == 'CONSTRAINT_PROVENANCE'
    changed = replace(config, requirements=())
    assert evaluate_constraints(changed, typed, units=environment[2]).diagnostics[0].code == 'CONSTRAINT_PROVENANCE'
    report = evaluate_constraints(config, typed, units=environment[2])
    assert report.passed and report.configuration is not config


def workstation(text=None, selections=None):
    text = text or (FIXTURES / 'migrated/titan_workstation_pro.dsl').read_text(encoding='utf-8')
    schemas, units = load_type_profile(FIXTURES / 'constraints/workstation_types.json')
    repo = JsonCatalogRepository.from_file(FIXTURES / 'constraints/workstation_catalog.json')
    choices = selections or {'CPU':['Intel_Core_i9_14900K'], 'Motherboard':['Asus_ProArt_Z790'], 'GPU':['NVIDIA_RTX_4080_Super']}
    config, typed = prepare(text, (repo, schemas, units), choices, name='Titan_Workstation_Pro')
    return evaluate_constraints(config, typed, units=units)


def test_unchanged_migrated_workstation_constraints():
    report = workstation()
    assert report.passed and len(report.outcomes) == 4
    assert report.configuration.completion.status == 'profile_missing'


def test_socket_power_and_chassis_failures():
    text = (FIXTURES / 'migrated/titan_workstation_pro.dsl').read_text(encoding='utf-8')
    # In-memory failure variant only; historical source/migrated fixture remain untouched.
    variant = text.replace('1000 W', '500 W').replace('450 mm', '300 mm')
    report = workstation(variant, {'CPU':['AMD_Ryzen_9_7950X'], 'Motherboard':['Asus_ProArt_Z790'], 'GPU':['NVIDIA_RTX_4090']})
    assert [o.status for o in report.outcomes] == ['failed', 'failed', 'passed', 'failed']
    assert not report.errors and not report.passed


@pytest.mark.parametrize('standard,passes', [('DDR5', True), ('DDR4', False)])
def test_ram_membership_variant(standard, passes):
    text = (FIXTURES / 'migrated/titan_workstation_pro.dsl').read_text(encoding='utf-8')
    text = text.replace('    Chassis ', f'    RAM MainRAM {{Standards: ["{standard}"]}}\n    Chassis ', 1)
    head, tail = text.rsplit('}', 1)
    variant = head+'Constraints {require RAM.Standards contains Motherboard.RAM_Type else "Memory type mismatch"}\n}'+tail
    report = workstation(variant)
    assert report.passed is passes
    assert report.outcomes[-1].message == (None if passes else 'Memory type mismatch')
