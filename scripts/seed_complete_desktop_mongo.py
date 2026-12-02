"""Create the CompleteDesktop local Mongo snapshot without replacing any revision.

Run with the project's Python environment. This intentionally targets local Mongo
only; old snapshots remain archived and are not deleted.
"""
from pathlib import Path
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from hardware_dsl.catalog.mongo_repository import import_catalog, export_catalog


def main():
    root = Path(__file__).resolve().parents[1]
    text = (root / 'data/complete_desktop_v2/catalog.json').read_text(encoding='utf-8')
    with MongoClient('mongodb://127.0.0.1:27017', timeoutMS=5000,
                     serverSelectionTimeoutMS=3000) as client:
        client.admin.command('ping')
        collection = client.hardware_dsl.catalog_snapshots
        revision = 'complete-desktop-v2'
        try:
            import_catalog(collection, revision, text)
            action = 'Created'
        except DuplicateKeyError:
            action = 'Already present'
        if export_catalog(collection, revision) != text:
            raise RuntimeError('Existing revision differs; nothing was overwritten. Review it before proceeding.')
        print(f'{action}: hardware_dsl.catalog_snapshots / {revision}; exact JSON readback verified.')


if __name__ == '__main__':
    main()
