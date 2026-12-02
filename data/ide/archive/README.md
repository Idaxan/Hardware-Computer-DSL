# Historical IDE catalogs

The default IDE now uses CompleteDesktop JSON and Mongo only. This archive retains
the earlier registry and managed expansion for historical regression tests and
explicit recovery. It is not loaded by the normal launcher. Earlier source
catalogs, examples, provenance and published snapshots are preserved.

Tests that exercise old workflows opt into this configuration through the
`legacy_resources` fixture. New application-default tests use `data/ide/backend.json`.
