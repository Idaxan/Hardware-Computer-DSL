"""Property typing and normalization, separate from selection and compatibility."""
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from types import MappingProxyType

from hardware_dsl.ast import nodes as ast
from hardware_dsl.domain.catalog import freeze_value, ComponentModel
from hardware_dsl.domain.types import TypeSpec, PropertySpec, SchemaRegistry
from hardware_dsl.domain.units import UnitRegistry, UnitError
from hardware_dsl.source import SourceSpan


@dataclass(frozen=True, slots=True, kw_only=True)
class TypeDiagnostic:
    code: str
    message: str
    path: tuple[str, ...] = ()
    span: SourceSpan | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class TypedValue:
    type: TypeSpec
    original: object
    value: object


@dataclass(frozen=True, slots=True, kw_only=True)
class PropertyValidation:
    values: Mapping[str, TypedValue]
    diagnostics: tuple[TypeDiagnostic, ...]

    @property
    def has_errors(self) -> bool:
        return bool(self.diagnostics)


class _Issues(Exception):
    def __init__(self, diagnostics):
        self.diagnostics = diagnostics


def diagnostic(code, message, value, path=()):
    return TypeDiagnostic(code=code, message=message, path=path, span=getattr(value, 'span', None))


def _scalar(value):
    if isinstance(value, ast.NullLiteral):
        return None
    if isinstance(value, (ast.StringLiteral, ast.NumberLiteral, ast.BooleanLiteral)):
        return value.value
    return value


def _entries(value):
    if isinstance(value, ast.ObjectValue):
        return [(p.key.text if isinstance(p.key, ast.Identifier) else p.key.value, p.value) for p in value.entries]
    if isinstance(value, Mapping):
        return list(value.items())
    return [(p.name.text, p.value) for p in value]


def _value(value, spec, units, path):
    expected = spec.type
    scalar = _scalar(value)
    def fail(code, message):
        raise _Issues((diagnostic(code, message, value, path),))
    if scalar is None:
        if not expected.nullable and expected.kind != 'null':
            fail('TYPE_NULL', 'Null is not allowed by this property schema')
        normalized = None
    elif expected.kind == 'quantity':
        symbol = value.unit.text if isinstance(value, ast.NumberLiteral) and value.unit else None
        number = scalar
        if isinstance(value, Mapping):
            if set(value) != {'value', 'unit'} or not isinstance(value['unit'], str):
                fail('TYPE_QUANTITY_SHAPE', 'JSON quantities require exactly value and unit fields')
            number, symbol = value['value'], value['unit']
        try:
            normalized = units.normalize(number, symbol, expected.dimension, infer=spec.infer_unit)
        except UnitError as exc:
            fail(exc.code, str(exc))
    elif isinstance(value, ast.NumberLiteral) and value.unit is not None:
        fail('TYPE_UNEXPECTED_UNIT', 'This property is not a measured quantity')
    elif expected.kind == 'string':
        if type(scalar) is not str:
            fail('TYPE_MISMATCH', 'Expected a string')
        normalized = scalar
    elif expected.kind == 'boolean':
        if type(scalar) is not bool:
            fail('TYPE_MISMATCH', 'Expected a boolean')
        normalized = scalar
    elif expected.kind in ('integer', 'decimal'):
        if type(scalar) is not int and not (expected.kind == 'decimal' and isinstance(scalar, Decimal)):
            fail('TYPE_MISMATCH', f'Expected {expected.kind}')
        if isinstance(scalar, Decimal) and not scalar.is_finite():
            fail('TYPE_NUMBER', 'Numbers must be finite')
        normalized = Decimal(scalar) if expected.kind == 'decimal' else scalar
    elif expected.kind == 'array':
        items = value.items if isinstance(value, ast.ArrayValue) else value
        if not isinstance(items, (tuple, list)):
            fail('TYPE_MISMATCH', 'Expected an array')
        results, errors = [], []
        for i, item in enumerate(items):
            try:
                results.append(_value(item, PropertySpec(type=expected.element), units, path+(str(i),)))
            except _Issues as exc:
                errors.extend(exc.diagnostics)
        if errors:
            raise _Issues(tuple(errors))
        normalized = tuple(results)
    elif expected.kind == 'object':
        if not isinstance(value, (ast.ObjectValue, Mapping)):
            fail('TYPE_MISMATCH', 'Expected an object')
        result = validate_property_block(value, expected.properties, units, path=path)
        if result.has_errors:
            raise _Issues(result.diagnostics)
        normalized = result.values
    else:
        fail('TYPE_MISMATCH', f'Expected {expected.kind}')
    original = value if isinstance(value, ast.Node) else freeze_value(value)
    return TypedValue(type=expected, original=original, value=normalized)


def validate_property_block(properties, schema: Mapping[str, PropertySpec], units: UnitRegistry,
                            *, path: tuple[str, ...] = ()) -> PropertyValidation:
    entries, results, errors = {}, {}, []
    for name, value in _entries(properties):
        entries.setdefault(name, []).append(value)
    for name, values in entries.items():
        location = path+(name,)
        if len(values) > 1:
            errors.append(diagnostic('TYPE_DUPLICATE_PROPERTY', f'Duplicate property {name!r}', values[1], location))
            continue
        if name not in schema:
            errors.append(diagnostic('TYPE_UNKNOWN_PROPERTY', f'Unregistered property {name!r}', values[0], location))
            continue
        try:
            results[name] = _value(values[0], schema[name], units, location)
        except _Issues as exc:
            errors.extend(exc.diagnostics)
    for name, spec in schema.items():
        if spec.required and name not in entries:
            errors.append(diagnostic('TYPE_MISSING_PROPERTY', f'Required property {name!r} is missing', properties, path+(name,)))
    return PropertyValidation(values=MappingProxyType(results), diagnostics=tuple(errors))


def validate_properties(category: str, properties, schemas: SchemaRegistry, units: UnitRegistry) -> PropertyValidation:
    schema = schemas.get(category)
    if schema is None:
        return PropertyValidation(values=MappingProxyType({}), diagnostics=(
            diagnostic('TYPE_UNKNOWN_CATEGORY', f'No property schema for category {category!r}', properties, (category,)),))
    return validate_property_block(properties, schema, units, path=(category,))


def validate_catalog_model(model: ComponentModel, schemas: SchemaRegistry, units: UnitRegistry) -> PropertyValidation:
    return validate_properties(model.category, model.specifications, schemas, units)
