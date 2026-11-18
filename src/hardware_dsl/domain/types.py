"""Immutable, data-defined property contracts; no parser/category keyword coupling."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType


@dataclass(frozen=True, slots=True, kw_only=True)
class TypeSpec:
    kind: str
    dimension: str | None = None
    element: 'TypeSpec | None' = None
    properties: Mapping[str, 'PropertySpec'] = field(default_factory=dict)
    nullable: bool = False

    def __post_init__(self):
        if self.kind not in {'string', 'integer', 'decimal', 'boolean', 'null', 'quantity', 'array', 'object', 'unknown', 'mixed'}:
            raise ValueError(f'Unknown type kind: {self.kind}')
        if (self.kind == 'quantity') != (isinstance(self.dimension, str) and bool(self.dimension)):
            raise ValueError('Only quantity types require a nonempty dimension')
        if self.kind == 'array' and self.element is None:
            raise ValueError('Array type needs an element type')
        if self.kind != 'array' and self.element is not None:
            raise ValueError('Only arrays have element types')
        if self.kind != 'object' and self.properties:
            raise ValueError('Only objects have property schemas')
        object.__setattr__(self, 'properties', MappingProxyType(dict(self.properties)))


@dataclass(frozen=True, slots=True, kw_only=True)
class PropertySpec:
    type: TypeSpec
    required: bool = False
    infer_unit: bool = False

    def __post_init__(self):
        if self.infer_unit and self.type.kind != 'quantity':
            raise ValueError('Only quantity properties can infer canonical units')


class SchemaRegistry:
    def __init__(self, categories: Mapping[str, Mapping[str, PropertySpec]]):
        self.categories = MappingProxyType({name: MappingProxyType(dict(specs)) for name, specs in categories.items()})

    def get(self, category: str) -> Mapping[str, PropertySpec] | None:
        return self.categories.get(category)


STRING = TypeSpec(kind='string')
INTEGER = TypeSpec(kind='integer')
DECIMAL = TypeSpec(kind='decimal')
BOOLEAN = TypeSpec(kind='boolean')
NULL = TypeSpec(kind='null')
UNKNOWN = TypeSpec(kind='unknown')
MIXED = TypeSpec(kind='mixed')
