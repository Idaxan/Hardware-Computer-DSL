"""Insert-only MongoDB catalog snapshots; client ownership stays with the caller.

Accepts a synchronous PyMongo Collection. No driver import is needed for JSON-only
applications or injected collection tests. Infrastructure exceptions propagate.
"""
from collections.abc import Mapping
import re
from typing import Any, Protocol

from hardware_dsl.domain.catalog import ComponentCategory, ComponentModel
from .json_repository import JsonCatalogRepository
from .repository import CatalogError

MAX_CATALOG_BYTES = 8 * 1024 * 1024


class WriteConcern(Protocol):
    @property
    def acknowledged(self) -> bool: ...


class SnapshotCollection(Protocol):
    @property
    def write_concern(self) -> WriteConcern: ...
    def find_one(self, filter: Mapping[str, Any]) -> Mapping[str, Any] | None: ...
    def insert_one(self, document: Mapping[str, Any]) -> Any: ...


def _revision(revision: str) -> None:
    if not isinstance(revision, str) or re.fullmatch(r'[A-Za-z0-9_.-]{1,128}', revision) is None:
        raise CatalogError('CATALOG_REVISION', 'Expected a 1-128 character ASCII revision identifier')


def _validate_text(text: str) -> JsonCatalogRepository:
    if not isinstance(text, str):
        raise CatalogError('CATALOG_STORAGE_SHAPE', 'catalog_json must be a string')
    try:
        size = len(text.encode('utf-8'))
    except UnicodeEncodeError as exc:
        raise CatalogError('CATALOG_ENCODING', 'Catalog text must be valid UTF-8') from exc
    if size > MAX_CATALOG_BYTES:
        raise CatalogError('CATALOG_SIZE', 'Catalog exceeds the 8 MiB UTF-8 storage limit')
    return JsonCatalogRepository(text)


def _load(collection: SnapshotCollection, revision: str) -> tuple[str, JsonCatalogRepository]:
    _revision(revision)
    document = collection.find_one({'_id': revision})
    if document is None:
        raise CatalogError('CATALOG_NOT_FOUND', f'No catalog revision {revision!r}')
    if (not isinstance(document, Mapping)
            or set(document) != {'_id', 'storage_version', 'catalog_json'}
            or document['_id'] != revision):
        raise CatalogError('CATALOG_STORAGE_SHAPE', 'Invalid snapshot document')
    if type(document['storage_version']) is not int or document['storage_version'] != 1:
        raise CatalogError('CATALOG_STORAGE_VERSION', 'Only integer storage_version 1 is supported')
    text = document['catalog_json']
    return text, _validate_text(text)


def import_catalog(collection: SnapshotCollection, revision: str, text: str) -> None:
    """Validate then insert a new revision; existing revisions are never replaced.

    PyMongo DuplicateKeyError and other driver errors propagate. A network failure
    may leave the write outcome unknown; inspect the revision before retrying.
    """
    _revision(revision)
    _validate_text(text)
    if not collection.write_concern.acknowledged:
        raise CatalogError('CATALOG_WRITE_CONCERN', 'Acknowledged writes are required')
    collection.insert_one({'_id': revision, 'storage_version': 1, 'catalog_json': text})


def export_catalog(collection: SnapshotCollection, revision: str) -> str:
    """Return validated original text; no file is written or overwritten."""
    text, _ = _load(collection, revision)
    return text


class MongoCatalogRepository:
    """Load one consistent snapshot, then serve the read-only repository contract."""

    def __init__(self, collection: SnapshotCollection, revision: str):
        _, self._snapshot = _load(collection, revision)

    def categories(self) -> tuple[ComponentCategory, ...]:
        return self._snapshot.categories()

    def get_category(self, name: str) -> ComponentCategory | None:
        return self._snapshot.get_category(name)

    def get_model(self, model_id: str) -> ComponentModel | None:
        return self._snapshot.get_model(model_id)
