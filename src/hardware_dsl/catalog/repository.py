"""Read-only boundary for JSON now and a future persistent adapter."""
from typing import Protocol
from hardware_dsl.domain.catalog import ComponentCategory, ComponentModel


class CatalogRepository(Protocol):
    def categories(self) -> tuple[ComponentCategory, ...]: ...
    def get_category(self, name: str) -> ComponentCategory | None: ...
    def get_model(self, model_id: str) -> ComponentModel | None: ...


class CatalogError(ValueError):
    """Invalid repository data, distinct from a DSL source resolution failure."""

    def __init__(self, code: str, message: str, *, location: str = '$'):
        self.code, self.location = code, location
        super().__init__(f'{location}: {code}: {message}')
