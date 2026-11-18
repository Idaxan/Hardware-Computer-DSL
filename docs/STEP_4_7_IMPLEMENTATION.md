# Step 4.7 MongoDB catalog snapshots

**Status: COMPLETE AND APPROVED for delivered scope. Not frozen.**

`catalog/mongo_repository.py` adds MongoCatalogRepository conforming to the existing
read-only CatalogRepository protocol, plus explicit import_catalog/export_catalog.
Earlier source modules and AST contracts are unchanged. The caller supplies a synchronous
PyMongo Collection and owns its client, credentials, timeouts and lifetime.

## Setup and use

MongoDB is the server; PyMongo is the Python client library. Both are needed for live
use. JSON-only execution and local adapter tests need neither. The owner approved installation in both project virtual environments and use of the
existing local MongoDB server. Verified: PyMongo 4.20.0, dnspython 2.9.2 and MongoDB
9.0.8 on Python 3.11.9 and 3.15.2. Reproduce with
`python -m pip install -r requirements-mongo.txt`, or install the optional package
extra with `python -m pip install -e ".[mongo]"`. The requirements file also pins the
transitive DNS dependency. Do not install the unrelated standalone `bson` package.

Once the dependency and server are available, run this Python example in the project
environment. It is not a Step 4.8 CLI command:

```python
from pathlib import Path
from pymongo import MongoClient
from hardware_dsl.catalog.mongo_repository import (
    MongoCatalogRepository, import_catalog, export_catalog,
)
from hardware_dsl.parser import parse_program
from hardware_dsl.validation.resolution import resolve_program

with MongoClient('mongodb://127.0.0.1:27017', timeoutMS=5000) as client:
    snapshots = client['hardware_dsl']['catalog_snapshots']
    text = Path('tests/fixtures/catalog/demo_catalog.json').read_text(encoding='utf-8')
    # Import once; repeating this revision raises DuplicateKeyError.
    import_catalog(snapshots, 'demo-v1', text)
    catalog = MongoCatalogRepository(snapshots, 'demo-v1')
    assert export_catalog(snapshots, 'demo-v1') == text

# Loaded snapshots remain usable after closing the client.
program = parse_program('Desktop "D" { CPU Main {ModelRef: "cpu-demo"} }',
                        source_id='example.dsl')
assert not resolve_program(program, catalog).has_errors
```

Supply authenticated URIs through private application configuration when needed;
never commit credentials. Driver errors propagate as infrastructure errors, not DSL
source errors. Resolution alone is not full hardware validation.

## Import/export and migration

One document stores `_id` (revision), `storage_version: 1`, and `catalog_json` (original
schema-version-1 text). Import validates before an acknowledged, insert-only write;
MongoDB's unique `_id` rejects existing revisions. Export validates the envelope and
catalog before returning original text. No files are overwritten. BSON stores text,
preserving exact Decimal values, large integers and numeric spellings.

To migrate JSON, import under a new revision and compare the exported text. To update,
prepare and validate a new snapshot, preserve stable product IDs, import under another
revision, then explicitly select it. Rollback selects the older revision. There is no
mutable current-revision pointer. Both backends currently use schema 1; future versions
need explicit conversion into new revisions, not silent repair. Unknown versions fail.

The API never updates or deletes existing data, or persists inline DSL declarations.
Administrators can still alter collections: loading revalidates external data and caches
an isolated snapshot. After an interrupted write, inspect the revision and compare its
export before retrying; a network failure may leave an unknown write outcome.

## Boundaries and verification

Catalog text is limited to 8 MiB UTF-8; revisions to 128 ASCII characters. These are
storage limits, not peak-memory or latency guarantees. The whole snapshot is loaded
once. There is no per-model server search, pagination or editing API; larger catalogs
need a later design. No compatibility or unit validation occurs in the adapter.
MongoDB's [16 MiB BSON limit](https://www.mongodb.com/docs/manual/core/document/)
leaves room for this envelope. See the documented [insert API](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/crud/insert/)
and [client timeouts](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/connection-options/csot/).

```powershell
.venv311/Scripts/python.exe -m pytest tests/catalog tests/validation -q
.venv/Scripts/python.exe -m pytest tests/catalog/test_mongo_repository.py -q
# Only with an authorized server and installed PyMongo:
$env:HARDWARE_DSL_TEST_MONGO_URI = 'mongodb://127.0.0.1:27017'
.venv311/Scripts/python.exe -m pytest tests/catalog/test_mongo_live.py -q
Remove-Item Env:HARDWARE_DSL_TEST_MONGO_URI
```

The opt-in live test writes a uniquely named collection in `hardware_dsl_test`, reloads
through another client, checks parity/export/duplicates, and drops only that collection.
Without the URI it skips; a skip does not satisfy persistence acceptance. Step 4.8
remains unauthorized.
