from decimal import Decimal, getcontext, localcontext
from pathlib import Path
import json
import pytest

from hardware_dsl.domain.type_profile import load_type_profile
from hardware_dsl.domain.types import TypeSpec, PropertySpec, INTEGER, BOOLEAN
from hardware_dsl.domain.units import UnitRegistry, UnitDefinition, UnitError
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.parser import parse_program
from hardware_dsl.validation.property_types import validate_properties, validate_property_block, validate_catalog_model
from hardware_dsl.validation.expression_types import check_expression
from hardware_dsl.validation.program_types import validate_program_types
from hardware_dsl.validation.resolution import resolve_program

FIXTURES = Path(__file__).parents[1] / 'fixtures'


@pytest.fixture(scope='module')
def profile():
    return load_type_profile(FIXTURES / 'types/demo_profile.json')


def properties(text):
    return parse_program('Desktop "D" {CPU C {'+text+'}}', source_id='types.dsl').declarations[0].items[0].properties


def expression(text):
    return parse_program('Ruleset R {require '+text+' else "x"}', source_id='types.dsl').declarations[0].requirements[0].expression


def test_conversion_inference_originals_and_context(profile):
    schemas, units = profile
    source = properties('TDP: 0.125 kW CoreCount: 8 Price: 100 Label: null')
    with localcontext() as context:
        context.prec = 3
        before = context.copy()
        result = validate_properties('CPU', source, schemas, units)
        assert context.prec == before.prec and context.flags == before.flags
    assert not result.has_errors
    tdp = result.values['TDP']
    assert tdp.original is source[0].value
    assert tdp.original.lexeme == '0.125'
    assert tdp.value.value == Decimal('125') and tdp.value.unit == 'W'
    assert tdp.value.original_unit == 'kW' and not tdp.value.inferred
    assert result.values['Price'].value == Decimal('100')
    inferred = validate_properties('CPU', properties('TDP: 125'), schemas, units)
    assert inferred.values['TDP'].value.inferred
    assert inferred.values['TDP'].value.original_unit is None


def test_rounding_and_linear_units(profile):
    _, units = profile
    number = Decimal('1.'+'2'*40)
    measurement = units.normalize(number, 'W', 'power')
    assert measurement.rounded and measurement.original_value == number
    assert len(measurement.value.as_tuple().digits) == 34
    assert units.normalize(1, 'GB', 'capacity').value == 1000000000
    assert units.normalize(1, 'GiB', 'capacity').value == 1073741824
    assert units.normalize(2, 'cm', 'length').value == 20


@pytest.mark.parametrize('value,symbol,dimension,code', [
    (1, 'watts', 'power', 'TYPE_UNKNOWN_UNIT'),
    (1, 'mm', 'power', 'TYPE_UNIT_DIMENSION'),
    (1, None, 'power', 'TYPE_UNIT_REQUIRED'),
    (True, 'W', 'power', 'TYPE_NUMBER'),
    (1.5, 'W', 'power', 'TYPE_NUMBER'),
    (Decimal('NaN'), 'W', 'power', 'TYPE_NUMBER'),
    (Decimal('1e1000000'), 'W', 'power', 'TYPE_NUMERIC_RANGE'),
])
def test_unit_errors(profile, value, symbol, dimension, code):
    with pytest.raises(UnitError) as error:
        profile[1].normalize(value, symbol, dimension)
    assert error.value.code == code


@pytest.mark.parametrize('text,code', [
    ('CoreCount: true', 'TYPE_MISMATCH'),
    ('CoreCount: 8.0', 'TYPE_MISMATCH'),
    ('Enabled: 1', 'TYPE_MISMATCH'),
    ('Socket: null', 'TYPE_NULL'),
    ('TDP: "120"', 'TYPE_NUMBER'),
    ('TDP: 120 mm', 'TYPE_UNIT_DIMENSION'),
    ('TDP: 120 Mystery', 'TYPE_UNKNOWN_UNIT'),
    ('Price: 120 W', 'TYPE_UNEXPECTED_UNIT'),
    ('Unknown: 3', 'TYPE_UNKNOWN_PROPERTY'),
    ('Tags: ["ok", 2]', 'TYPE_MISMATCH'),
    ('Details: {}', 'TYPE_MISSING_PROPERTY'),
    ('Details: {Revision: 1, Extra: true}', 'TYPE_UNKNOWN_PROPERTY'),
    ('CoreCount: 1 CoreCount: 2', 'TYPE_DUPLICATE_PROPERTY'),
])
def test_property_errors(profile, text, code):
    result = validate_properties('CPU', properties(text), *profile)
    assert any(d.code == code for d in result.diagnostics)
    assert all(d.path for d in result.diagnostics)


def test_nested_values_and_catalog_quantities(profile):
    result = validate_properties('CPU', properties('Details: {Revision: 1} Tags: ["a", "b"]'), *profile)
    assert not result.has_errors
    assert result.values['Details'].value['Revision'].value == 1
    assert [t.value for t in result.values['Tags'].value] == ['a', 'b']
    catalog = JsonCatalogRepository.from_file(FIXTURES / 'catalog/demo_catalog.json')
    for name in ('cpu-demo', 'ram-demo', 'accelerator-demo'):
        checked = validate_catalog_model(catalog.get_model(name), *profile)
        assert not checked.has_errors
    measured = validate_catalog_model(catalog.get_model('cpu-demo'), *profile).values['TDP']
    assert measured.original['unit'] == 'W' and measured.value.value == 120
    assert validate_properties('RAM', {'Capacity': 16}, *profile).diagnostics[0].code == 'TYPE_UNIT_REQUIRED'
    bad = validate_properties('RAM', {'Capacity': {'value': 16, 'unit': 'GB', 'extra': True}}, *profile)
    assert bad.diagnostics[0].code == 'TYPE_QUANTITY_SHAPE'


@pytest.mark.parametrize('text,kind', [
    ('1 + 2 * 3', 'integer'), ('1 / 2', 'decimal'), ('-1 W + 2 kW', 'quantity'),
    ('2 * 1 W', 'quantity'), ('1 W * 2', 'quantity'), ('1 W / 2', 'quantity'),
    ('1 W < 1 kW', 'boolean'), ('"a" == "b"', 'boolean'),
    ('[1, 2.0] contains 1', 'boolean'), ('1 in [1, 2]', 'boolean'),
    ('[] contains "a"', 'boolean'), ('1 / 0 > 2', 'boolean'),
])
def test_expression_matrix(profile, text, kind):
    result = check_expression(expression(text), profile[1])
    assert not result.diagnostics and not result.deferred
    assert result.type.kind == kind


@pytest.mark.parametrize('text', [
    '1 W + 100', '1 W < 1 mm', '1 W * 2 W', '1 W / 2 W', '1 / 2 W',
    '"a" + 1', '"a" < "b"', '-true', '1 contains 2', '1 in ["x"]',
    '[1, "x"] contains 1', 'true == 1',
])
def test_invalid_expression_matrix(profile, text):
    assert check_expression(expression(text), profile[1]).diagnostics


def test_require_boolean_deferred_references_and_no_expression_inference(profile):
    units = profile[1]
    assert check_expression(expression('123'), units, require_boolean=True).diagnostics[0].code == 'TYPE_REQUIRE_BOOLEAN'
    unknown = check_expression(expression('CPU.TDP + 100 W > 1 W'), units, require_boolean=True)
    assert not unknown.diagnostics and len(unknown.deferred) == 1
    assert check_expression(expression('CPU.TDP + "bad"'), units).diagnostics
    resolver = lambda ref: TypeSpec(kind='quantity', dimension='power')
    assert not check_expression(expression('CPU.TDP + 100 W > 1 W'), units, resolver, require_boolean=True).diagnostics
    assert check_expression(expression('CPU.TDP + 100 > 1 W'), units, resolver).diagnostics


def test_program_catalog_inline_bundle_and_requirements(profile):
    catalog = JsonCatalogRepository.from_file(FIXTURES / 'catalog/demo_catalog.json')
    source = '''Ruleset R {require CPU.TDP > 0 W else "x"}
    Desktop "D" {CPU Main {ModelRef: "cpu-demo" Quantity: 0}
      Config C {minSelections: 0 maxSelections: 1
        O {Category: "Accelerator" Specifications: {Lanes: 8} PriceDelta: 10}
        B {Components: [{ModelRef: "ram-demo", Quantity: 2}]}
      }
      Constraints {apply R require true else "x"}
      Constraints {require 1 W < 2 W else "x"}
    }'''
    program = parse_program(source, source_id='program.dsl')
    resolved = resolve_program(program, catalog)
    typed = validate_program_types(resolved, *profile)
    assert not typed.has_errors and len(typed.requirements) == 3
    assert len(typed.deferred_references) == 1
    assert typed.resolution.program is program
    assert [b.role for b in typed.blocks].count('catalog') == 2
    # Quantity positivity and selection feasibility are deliberately later steps.


def test_program_errors_and_resolution_prerequisite(profile):
    catalog = JsonCatalogRepository.from_file(FIXTURES / 'catalog/demo_catalog.json')
    bad = parse_program('Desktop "D" {CPU C {ModelRef: "missing"}}', source_id='x')
    assert validate_program_types(resolve_program(bad, catalog), *profile).diagnostics[0].code == 'TYPE_RESOLUTION_REQUIRED'
    bad = parse_program('Desktop "D" {CPU C {CoreCount: true} Config G {minSelections: "one" O {Category: "CPU" Specifications: {Socket: 1}}} Constraints {require 1 else "x"}}', source_id='x')
    typed = validate_program_types(resolve_program(bad, catalog), *profile)
    assert len(typed.diagnostics) == 4
    assert any(d.code == 'TYPE_REQUIRE_BOOLEAN' for d in typed.diagnostics)


def test_registry_validation_and_dynamic_category(profile, tmp_path):
    with pytest.raises(ValueError):
        UnitRegistry([UnitDefinition(symbol='W', dimension='power', factor=Decimal(0))], {'power': 'W'})
    data = json.loads((FIXTURES / 'types/demo_profile.json').read_text())
    data['categories']['NewHardware'] = {'Slots': {'type': {'kind': 'integer'}}}
    path = tmp_path / 'profile.json'
    path.write_text(json.dumps(data))
    schemas, units = load_type_profile(path)
    assert not validate_properties('NewHardware', {'Slots': 4}, schemas, units).has_errors
    assert validate_properties('OtherHardware', {}, schemas, units).has_errors
    data['canonical']['power'] = 'kW'
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        load_type_profile(path)
