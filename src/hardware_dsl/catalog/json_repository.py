"""Version-1 local catalog snapshots. Loading never writes or repairs the source."""
import json
from decimal import Decimal
from pathlib import Path
import re
from types import MappingProxyType

from hardware_dsl.domain.catalog import ComponentCategory, ComponentModel
from .repository import CatalogError


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CatalogError('CATALOG_DUPLICATE_KEY', f'Duplicate JSON key {key!r}')
        result[key] = value
    return result


def _constant(value):
    raise CatalogError('CATALOG_INVALID_JSON', f'Non-JSON number {value}')


def _shape(value, required, optional, location):
    if not isinstance(value, dict) or not required <= value.keys() or value.keys() - required - optional:
        raise CatalogError('CATALOG_SHAPE', f'Expected fields {sorted(required)}; optional {sorted(optional)}', location=location)


def _string(value, location):
    if not isinstance(value, str) or not value.strip():
        raise CatalogError('CATALOG_SHAPE', 'Expected a nonempty string', location=location)
    return value


class JsonCatalogRepository:
    def __init__(self, text: str):
        try:
            data = json.loads(text, object_pairs_hook=_pairs, parse_float=Decimal, parse_constant=_constant)
        except json.JSONDecodeError as exc:
            raise CatalogError('CATALOG_INVALID_JSON', exc.msg, location=f'line {exc.lineno}:{exc.colno}') from exc
        _shape(data, {'schema_version', 'categories', 'models'}, set(), '$')
        if type(data['schema_version']) is not int or data['schema_version'] != 1:
            raise CatalogError('CATALOG_VERSION', 'Only integer schema_version 1 is supported')
        if not isinstance(data['categories'], list) or not isinstance(data['models'], list):
            raise CatalogError('CATALOG_SHAPE', 'categories and models must be arrays')
        categories = {}
        for i, row in enumerate(data['categories']):
            location = f'$.categories[{i}]'
            _shape(row, {'name'}, {'description'}, location)
            name = _string(row['name'], location+'.name')
            if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name) is None:
                raise CatalogError('CATALOG_CATEGORY_NAME', 'Category must have identifier spelling', location=location)
            if name in categories:
                raise CatalogError('CATALOG_DUPLICATE_CATEGORY', name, location=location)
            if not isinstance(row.get('description', ''), str):
                raise CatalogError('CATALOG_SHAPE', 'description must be a string', location=location)
            categories[name] = ComponentCategory(name=name, description=row.get('description', ''))
        models = {}
        for i, row in enumerate(data['models']):
            location = f'$.models[{i}]'
            _shape(row, {'id', 'name', 'category', 'specifications'}, {'manufacturer'}, location)
            model_id = _string(row['id'], location+'.id')
            name = _string(row['name'], location+'.name')
            category = _string(row['category'], location+'.category')
            if model_id in models:
                raise CatalogError('CATALOG_DUPLICATE_ID', model_id, location=location)
            if category not in categories:
                raise CatalogError('CATALOG_UNKNOWN_CATEGORY', category, location=location)
            if not isinstance(row['specifications'], dict):
                raise CatalogError('CATALOG_SHAPE', 'specifications must be an object', location=location)
            manufacturer = row.get('manufacturer')
            if 'manufacturer' in row:
                _string(manufacturer, location+'.manufacturer')
            models[model_id] = ComponentModel(id=model_id, name=name, category=category,
                manufacturer=manufacturer, specifications=row['specifications'])
        self._categories = MappingProxyType(categories)
        self._models = MappingProxyType(models)

    @classmethod
    def from_file(cls, path: str | Path) -> 'JsonCatalogRepository':
        # OSError remains an I/O failure, not a fabricated DSL/catalog diagnostic.
        return cls(Path(path).read_text(encoding='utf-8'))

    def categories(self) -> tuple[ComponentCategory, ...]:
        return tuple(self._categories.values())

    def get_category(self, name: str) -> ComponentCategory | None:
        return self._categories.get(name)

    def get_model(self, model_id: str) -> ComponentModel | None:
        return self._models.get(model_id)
