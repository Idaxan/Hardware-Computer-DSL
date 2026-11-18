"""Opt-in real persistence check. Never connect unless explicitly configured."""
import os
from uuid import uuid4

import pytest

from hardware_dsl.catalog.mongo_repository import MongoCatalogRepository, export_catalog, import_catalog
from test_mongo_repository import TEXT, assert_contract


def test_live_persistence_contract():
    uri = os.environ.get('HARDWARE_DSL_TEST_MONGO_URI')
    if not uri:
        pytest.skip('Set HARDWARE_DSL_TEST_MONGO_URI to enable real MongoDB verification')
    pymongo = pytest.importorskip('pymongo')
    name = 'step47_' + uuid4().hex
    with pymongo.MongoClient(uri, timeoutMS=5000) as writer:
        collection = writer['hardware_dsl_test'][name]
        try:
            import_catalog(collection, 'v1', TEXT)
            with pymongo.MongoClient(uri, timeoutMS=5000) as reader:
                reloaded = reader['hardware_dsl_test'][name]
                assert_contract(MongoCatalogRepository(reloaded, 'v1'))
                assert export_catalog(reloaded, 'v1') == TEXT
                with pytest.raises(pymongo.errors.DuplicateKeyError):
                    import_catalog(reloaded, 'v1', TEXT)
                assert reloaded.count_documents({}) == 1
        finally:
            # Only this test's unique collection; never a database-wide drop.
            collection.drop()
