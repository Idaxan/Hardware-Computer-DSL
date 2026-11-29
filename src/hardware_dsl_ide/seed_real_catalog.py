"""Publish the curated snapshot without replacing any existing Mongo data."""
import os
from pathlib import Path

from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.catalog.mongo_repository import export_catalog, import_catalog

REVISION = 'real-hardware-v1'
CATALOG = Path(__file__).resolve().parents[2] / 'data/real_hardware/catalog.json'


def publish(collection, text: str) -> str:
    """Insert a new snapshot, or verify an identical existing revision."""
    JsonCatalogRepository(text)
    if collection.find_one({'_id': REVISION}) is not None:
        if export_catalog(collection, REVISION) != text:
            raise ValueError('Existing revision differs; refusing to overwrite it.')
        return 'Already present; identical snapshot verified.'
    import_catalog(collection, REVISION, text)
    if export_catalog(collection, REVISION) != text:
        raise ValueError('Published snapshot did not match the source.')
    return 'Imported and verified new snapshot.'


def main() -> int:
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError

    # Preserve exact bytes so JSON and Mongo expose the same snapshot digest.
    text = CATALOG.read_bytes().decode('utf-8')
    uri = os.environ.get('HARDWARE_DSL_MONGO_URI', 'mongodb://127.0.0.1:27017')
    try:
        with MongoClient(uri, timeoutMS=5000) as client:
            result = publish(client['hardware_dsl']['catalog_snapshots'], text)
    except PyMongoError:
        print('Mongo operation failed. Check the local service and URI. '
              'Retry verifies any existing revision; no overwrite is performed.')
        return 1
    print(f'{REVISION}: {result}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
