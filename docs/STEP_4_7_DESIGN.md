# Step 4.7 design

**Status: IMPLEMENTED AND APPROVED for delivered scope. See STEP_4_7_APPROVAL_RECORD.md.**

Implement a MongoDB snapshot adapter without changing CatalogRepository, AST,
grammar, or the JSON repository. Stop before Step 4.8. The owner's conditional
approval applies only after the necessary checks pass; no freeze is requested.

## Storage and migration

Use one document per immutable catalog revision in a caller-owned collection:
`{_id: revision, storage_version: 1, catalog_json: text}`. Revision is an explicit
ASCII identifier (1–128 characters, letters/digits/underscore/dot/hyphen).
The embedded text is the existing schema-version-1 catalog, validated before any
write and on every repository load. It preserves decimal precision, large integers,
key spellings and nested values without conversion to BSON numeric types.

Import is insert-only, acknowledged, using MongoDB's unique `_id`. Never replace
an existing revision, drop a collection, persist inline DSL definitions, or write
during resolution. An operator selects a new revision explicitly after importing;
rollback selects the previous revision. Export returns the exact imported text.
Future storage/schema versions require explicit migration into new revisions;
unknown versions fail closed. No automatic schema repair or current-revision pointer.

Limit catalog text to 8 MiB UTF-8, leaving space under MongoDB's 16 MiB BSON document
limit. This is a storage limit, not a runtime memory guarantee. Whole-snapshot loading
and no server-side model search are intentional for the current read-only interface;
larger catalogs/query editing require a later design. Each loaded repository is an
in-memory immutable snapshot and makes no further database calls.

## Modules and ownership

`catalog/mongo_repository.py`: MongoCatalogRepository, import_catalog,
export_catalog, narrow collection protocol. Reuse JsonCatalogRepository validation
and records. Accept an injected synchronous PyMongo Collection; caller owns client,
credentials, timeouts, permissions and lifetime. No connection on module import,
no environment credential reads, and no dependency on MongoDB in parsing/validation.
PyMongo is an optional runtime dependency, not part of the base DSL installation.

CatalogError identifies invalid content/envelopes/revisions and missing snapshots.
Driver connection/authentication/duplicate-key/write errors propagate as infrastructure
errors, never DSL diagnostics. Reject unacknowledged write concern before insertion.
An interrupted write can have an unknown outcome: inspect that explicit revision
before retrying, never overwrite it.

## Necessary acceptance checks

Shared JSON/Mongo contract: category/model lookup, case sensitivity, exact Decimal
and integer values, deep immutability, dynamic categories, resolver interoperability.
Adapter checks: invalid import writes nothing, duplicate revisions are not replaced,
version/envelope/missing failures, export/import fidelity, size limit, write concern,
transport failure propagation and snapshot isolation after loading.
One optional live test imports into a uniquely named temporary collection, reloads
through a second client, checks parity/export/duplicate protection and cleans up only
that collection. Test-double results do not prove live persistence. Report any live
verification gap rather than declaring the full step approved.

MongoDB references: [document limit](https://www.mongodb.com/docs/manual/core/document/),
[PyMongo insert API](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/crud/insert/),
[client timeouts](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/connection-options/csot/).
