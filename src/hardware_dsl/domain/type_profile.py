"""Load explicit version-1 type/unit data; never infer schemas from DSL spelling."""
import json
from decimal import Decimal
from pathlib import Path
from .types import TypeSpec, PropertySpec, SchemaRegistry
from .units import UnitDefinition, UnitRegistry


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate type-profile key: {key}')
        result[key] = value
    return result


def _shape(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() or value.keys()-set(required)-set(optional):
        raise ValueError(f'Invalid profile record; expected {required}, optional {optional}')


def _type(data):
    _shape(data, {'kind'}, {'dimension', 'element', 'properties', 'nullable'})
    if data['kind'] in ('unknown', 'mixed'):
        raise ValueError('Inference-only types cannot be property schemas')
    if type(data.get('nullable', False)) is not bool:
        raise ValueError('nullable must be boolean')
    return TypeSpec(kind=data['kind'], dimension=data.get('dimension'),
        element=_type(data['element']) if 'element' in data else None,
        properties=_properties(data.get('properties', {})), nullable=data.get('nullable', False))


def _properties(data):
    if not isinstance(data, dict):
        raise ValueError('properties must be an object')
    result = {}
    for name, spec in data.items():
        _shape(spec, {'type'}, {'required', 'infer_unit'})
        if any(type(spec.get(key, False)) is not bool for key in ('required', 'infer_unit')):
            raise ValueError('Property flags must be booleans')
        result[name] = PropertySpec(type=_type(spec['type']), required=spec.get('required', False),
                                    infer_unit=spec.get('infer_unit', False))
    return result


def load_type_profile(path: str | Path) -> tuple[SchemaRegistry, UnitRegistry]:
    def constant(value):
        raise ValueError(f'Invalid JSON number {value}')
    data = json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=_pairs,
                      parse_float=Decimal, parse_constant=constant)
    _shape(data, {'schema_version', 'units', 'canonical', 'categories'})
    if type(data['schema_version']) is not int or data['schema_version'] != 1:
        raise ValueError('Only type-profile schema version 1 is supported')
    if not isinstance(data['units'], list) or not isinstance(data['canonical'], dict) or not isinstance(data['categories'], dict):
        raise ValueError('Invalid profile collections')
    units = []
    for entry in data['units']:
        _shape(entry, {'symbol', 'dimension', 'factor'})
        if any(not isinstance(entry[k], str) for k in ('symbol', 'dimension')) or type(entry['factor']) is bool:
            raise ValueError('Invalid unit fields')
        units.append(UnitDefinition(symbol=entry['symbol'], dimension=entry['dimension'], factor=Decimal(entry['factor'])))
    registry = UnitRegistry(units, data['canonical'])
    schemas = SchemaRegistry({category: _properties(properties) for category, properties in data['categories'].items()})
    for properties in schemas.categories.values():
        todo = [p.type for p in properties.values()]
        while todo:
            type_ = todo.pop()
            if type_.kind == 'quantity' and type_.dimension not in registry.canonical:
                raise ValueError(f'Unknown schema dimension: {type_.dimension}')
            if type_.element is not None:
                todo.append(type_.element)
            todo.extend(p.type for p in type_.properties.values())
    return schemas, registry
