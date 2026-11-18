"""Catalog identities and immutable raw data, not syntax or materialized instances."""
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from types import MappingProxyType
from typing import TypeAlias

CatalogValue: TypeAlias = str | int | Decimal | bool | None | tuple['CatalogValue', ...] | Mapping[str, 'CatalogValue']


def freeze_value(value: CatalogValue) -> CatalogValue:
    """Copy containers so caller mutations cannot change reusable catalog products."""
    if isinstance(value, Mapping):
        return MappingProxyType({key: freeze_value(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(freeze_value(item) for item in value)
    if value is None or isinstance(value, (str, int, Decimal)):
        return value
    raise TypeError(f'Unsupported catalog value: {type(value).__name__}')


@dataclass(frozen=True, slots=True, kw_only=True)
class ComponentCategory:
    name: str
    description: str = ''


@dataclass(frozen=True, slots=True, kw_only=True)
class ComponentModel:
    id: str
    name: str
    category: str
    specifications: Mapping[str, CatalogValue]
    manufacturer: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, 'specifications', freeze_value(self.specifications))
