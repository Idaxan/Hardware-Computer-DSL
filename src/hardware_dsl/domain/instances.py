"""Materialized configuration identities, separate from catalog products and ASTs."""
from dataclasses import dataclass
from collections.abc import Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING
from hardware_dsl.ast.nodes import Node

if TYPE_CHECKING:
    from hardware_dsl.validation.property_types import TypedValue


@dataclass(frozen=True, slots=True, kw_only=True)
class ComponentInstance:
    name: str
    category: str
    catalog_model_id: str | None
    source: Node
    properties: Mapping[str, 'TypedValue']

    def __post_init__(self):
        object.__setattr__(self, 'properties', MappingProxyType(dict(self.properties)))
