"""Shared repository contracts plus storage boundaries; no simulated live claims."""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.catalog.mongo_repository import (
    MAX_CATALOG_BYTES, MongoCatalogRepository, export_catalog, import_catalog,
)
from hardware_dsl.catalog.repository import CatalogError, CatalogRepository
from hardware_dsl.parser import parse_program
from hardware_dsl.validation.resolution import resolve_program

TEXT = (Path(__file__).parents[1] / 'fixtures/catalog/demo_catalog.json').read_text(encoding='utf-8')


class MemoryCollection:
    """Minimal operation double, not an implementation of MongoDB semantics."""
    def __init__(self):
        self.documents = {}
        self.write_concern = SimpleNamespace(acknowledged=True)
        self.reads = 0

    def insert_one(self, document):
        if document['_id'] in self.documents:
            raise RuntimeError('duplicate revision')
        self.documents[document['_id']] = deepcopy(document)

    def find_one(self, filter):
        self.reads += 1
        return deepcopy(self.documents.get(filter['_id']))


def assert_contract(repo: CatalogRepository):
    assert [c.name for c in repo.categories()] == ['CPU', 'RAM', 'GPU', 'Accelerator']
    assert repo.get_category('Accelerator').description
    assert repo.get_category('accelerator') is None
    assert repo.get_model('CPU-DEMO') is None
    cpu = repo.get_model('cpu-demo')
    assert cpu.manufacturer == 'Example Vendor'
    assert cpu.specifications['Price'] == Decimal('100.25')
    assert isinstance(cpu.specifications['Price'], Decimal)
    assert repo.get_model('ram-demo').specifications['Standards'] == ('ExampleDDR',)
    with pytest.raises(TypeError):
        cpu.specifications['TDP']['value'] = 0
    program = parse_program('Desktop "D" { Accelerator A {ModelRef: "accelerator-demo"} }', source_id='contract.dsl')
    assert not resolve_program(program, repo).has_errors


@pytest.mark.parametrize('backend', ['json', 'mongo'])
def test_shared_repository_contract(backend):
    collection = MemoryCollection()
    if backend == 'json':
        repo = JsonCatalogRepository(TEXT)
    else:
        import_catalog(collection, 'v1', TEXT)
        repo = MongoCatalogRepository(collection, 'v1')
    assert_contract(repo)


def test_exact_export_and_snapshot_isolation():
    collection = MemoryCollection()
    text = TEXT.replace('100.25', '12345678901234567890.12345678901234567890').replace('"Lanes": 8', '"Lanes": 1234567890123456789012345678901234567890')
    import_catalog(collection, 'v1', text)
    repo = MongoCatalogRepository(collection, 'v1')
    assert repo.get_model('cpu-demo').specifications['Price'] == Decimal('12345678901234567890.12345678901234567890')
    assert repo.get_model('accelerator-demo').specifications['Lanes'] == 1234567890123456789012345678901234567890
    assert export_catalog(collection, 'v1') == text
    import_catalog(collection, 'v2', export_catalog(collection, 'v1'))
    assert MongoCatalogRepository(collection, 'v2').get_model('cpu-demo') == repo.get_model('cpu-demo')
    reads = collection.reads
    collection.documents.clear()
    assert repo.get_model('cpu-demo') is not None
    assert repo.categories()
    assert collection.reads == reads


@pytest.mark.parametrize('revision', ['', 'x y', '$x', 'x' * 129, 'é', None, {'$ne': ''}])
def test_invalid_revision_never_contacts_storage(revision):
    collection = MemoryCollection()
    for operation in [lambda: import_catalog(collection, revision, TEXT),
                      lambda: MongoCatalogRepository(collection, revision),
                      lambda: export_catalog(collection, revision)]:
        with pytest.raises(CatalogError, match='CATALOG_REVISION'):
            operation()
    assert collection.reads == 0 and not collection.documents


@pytest.mark.parametrize('text,code', [
    ('{', 'CATALOG_INVALID_JSON'),
    (TEXT.replace('"schema_version": 1', '"schema_version": 2'), 'CATALOG_VERSION'),
    (TEXT.replace('"category": "CPU"', '"category": "Missing"'), 'CATALOG_UNKNOWN_CATEGORY'),
    (TEXT.replace('"id": "ram-demo"', '"id": "cpu-demo"'), 'CATALOG_DUPLICATE_ID'),
    (TEXT.replace('"Price": 100.25', '"Price": NaN'), 'CATALOG_INVALID_JSON'),
    (None, 'CATALOG_STORAGE_SHAPE'),
    ('\ud800', 'CATALOG_ENCODING'),
])
def test_invalid_import_writes_nothing(text, code):
    collection = MemoryCollection()
    with pytest.raises(CatalogError, match=code):
        import_catalog(collection, 'v1', text)
    assert not collection.documents


@pytest.mark.parametrize('change,code', [
    (lambda d: d.update(extra=1), 'CATALOG_STORAGE_SHAPE'),
    (lambda d: d.pop('catalog_json'), 'CATALOG_STORAGE_SHAPE'),
    (lambda d: d.update(_id='other'), 'CATALOG_STORAGE_SHAPE'),
    (lambda d: d.update(storage_version=True), 'CATALOG_STORAGE_VERSION'),
    (lambda d: d.update(storage_version=2), 'CATALOG_STORAGE_VERSION'),
    (lambda d: d.update(catalog_json='{}'), 'CATALOG_SHAPE'),
])
def test_corrupt_storage_fails_closed(change, code):
    collection = MemoryCollection()
    import_catalog(collection, 'v1', TEXT)
    change(collection.documents['v1'])
    with pytest.raises(CatalogError, match=code):
        MongoCatalogRepository(collection, 'v1')
    with pytest.raises(CatalogError, match=code):
        export_catalog(collection, 'v1')


def test_missing_duplicate_and_unacknowledged_writes():
    collection = MemoryCollection()
    with pytest.raises(CatalogError, match='CATALOG_NOT_FOUND'):
        MongoCatalogRepository(collection, 'missing')
    import_catalog(collection, 'v1', TEXT)
    with pytest.raises(RuntimeError, match='duplicate'):
        import_catalog(collection, 'v1', TEXT.replace('100.25', '999.0'))
    assert export_catalog(collection, 'v1') == TEXT
    collection.write_concern.acknowledged = False
    with pytest.raises(CatalogError, match='CATALOG_WRITE_CONCERN'):
        import_catalog(collection, 'v2', TEXT)
    assert set(collection.documents) == {'v1'}


def test_utf8_size_boundary():
    collection = MemoryCollection()
    # UTF-8 byte count, not character count; padding remains valid JSON whitespace.
    text = TEXT.replace('Example Vendor', 'Éxample Vendor')
    padded = text + ' ' * (MAX_CATALOG_BYTES - len(text.encode('utf-8')))
    import_catalog(collection, 'boundary', padded)
    with pytest.raises(CatalogError, match='CATALOG_SIZE'):
        import_catalog(collection, 'too-large', padded + ' ')
    assert set(collection.documents) == {'boundary'}


def test_infrastructure_errors_are_not_catalog_or_dsl_errors():
    class FailingCollection(MemoryCollection):
        def find_one(self, filter):
            raise ConnectionError('unavailable')

        def insert_one(self, document):
            raise ConnectionError('unavailable')

    collection = FailingCollection()
    with pytest.raises(ConnectionError):
        MongoCatalogRepository(collection, 'v1')
    with pytest.raises(ConnectionError):
        import_catalog(collection, 'v1', TEXT)
