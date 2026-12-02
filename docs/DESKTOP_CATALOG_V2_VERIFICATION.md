# Desktop catalog v2 — implementation and verification

2026-11-29 — IMPLEMENTED AND VERIFIED FOR OWNER REVIEW. Owner approved five
products per current category, matching JSON/Mongo resources, and a guide.
No freeze, commit, push or new computer publication performed.

## Design and acceptance

Use a separate immutable `complete-desktop-v2` catalog revision with five products
in each of the eight existing desktop categories. Retain the starter's product
IDs, required facts, applied rules and three memory choices. Keep only the JSON
and Mongo aliases active. Record manufacturer sources and normalization/fit
conditions. Verify record types, browsing counts, representative compatible and
incompatible builds, publication regression and live Mongo equality.

This is data expansion, not grammar, AST or compatibility-engine redesign.
Type/completion profiles are copied byte-for-byte from v1. The completion profile
is still named `real-desktop-v1`. The eight categories and 15 applied requirements
retain their meaning. Existing CPU facts are supplemented with architecture and
integrated-graphics presence; old values are retained.

## Delivered files

- Added `data/complete_desktop_v2/catalog.json`, `sources.json`, `types.json`,
  `completion.json`, `.gitattributes`, `README.md` and `PRODUCTS.md`.
- Updated `data/ide/backend.json`: aliases `complete-desktop-json` and
  `complete-desktop-mongo` both target revision `complete-desktop-v2`; no other
  active catalog aliases. Profiles point at this data folder.
- Updated `scripts/seed_complete_desktop_mongo.py` to insert/verify v2 locally.
- Added `tests/ide/test_desktop_catalog_v2.py`; updated active-catalog count/revision
  expectations in `test_complete_desktop.py` and `test_complete_starter.py`.
- Added `docs/DESKTOP_CATALOG_V2_GUIDE.md` and this verification record; linked the
  documentation index and updated the earlier CompleteDesktop walkthrough's entry.

The working tree already contained the editable-starter and catalog-consolidation
changes from the preceding task. They are preserved; the previously missing
starter endpoint import is included in the passing frontend/starter checks below.

## Necessary automated checks

Python 3.11 project environment:

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_desktop_catalog_v2.py tests/ide/test_complete_starter.py tests/ide/test_complete_desktop.py tests/ide/test_frontend.py tests/ide/test_catalog_admin.py tests/ide/test_mongo_connection.py -q
```

**72 passed, 1 skipped, 0 failed**, 17.11 seconds. The skipped test is the explicit
live-Mongo check, run separately below. One existing Starlette/HTTPX deprecation
warning; no dependency installation or upgrade.

Coverage includes:

- Exactly 40 unique models; five per category; all records pass the strict type
  profile and all stored specification fields have source coverage.
- Existing starter product IDs and original values remain available.
- Capabilities expose exactly two catalog choices with v2 revisions. Each category
  returns five browse results. Old starter/real aliases are not active.
- The authenticated starter returns an editable project whose generated DSL matches
  the supplied source. All three choices reach Complete-mode validation through
  the real bounded parser API.
- Starter, compact and roomier reference builds pass each of three RAM selections.
- Two actual catalog mismatches fail: ATX board in Pop Mini Air; 160 mm PSU in
  that case's 150 mm allowance. Existing missing-hardware, missing-fact and
  incompatible-value tests also pass.
- Temporary model publication/readback, catalog administration, authentication,
  frontend assets and safe Mongo error handling regressions pass.

## Actual local Mongo verification

Inserted and read back `hardware_dsl.catalog_snapshots`, `_id: complete-desktop-v2`
at `127.0.0.1:27017`. Older revision documents were not deleted or overwritten.
The import uses the existing insert-only repository helper.

```powershell
.\.venv311\Scripts\python.exe scripts/seed_complete_desktop_mongo.py
$env:HARDWARE_DSL_TEST_LOCAL_CATALOG_V2 = '1'
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_desktop_catalog_v2.py::test_live_mongo_matches_json_and_validates -q
```

**1 passed, 0 failed**, 2.32 seconds. All 40 model records and the catalog text
hash match JSON; all nine representative build/selection cases pass on live Mongo.
Rerunning the import reported **Already present; exact JSON readback verified**.
No live website or model publication was created by these tests.

## Integrity and local checks

Before/after SHA-256 manifest comparison matched for 83 files covering the core
DSL source, Phase 3 baseline/verification, EBNF/CFG, historical reference files,
the v1 desktop data and existing published snapshots. JavaScript syntax checks
for the previously changed starter files passed. `git diff --check` passed;
Git emitted only line-ending conversion notices. Runtime was Python 3.11.9.

## Limits and remaining work

This revision covers AM5/DDR5 desktops, single modules, bare M.2 NVMe SSDs, air
coolers and conventional PCIe 8-pin GPU power. Case fit assumptions are explicit
in source notes: conservative Meshify storage/cage limits and baseline cooling
layout. BIOS, QVL, thermal performance, multi-component resource counting,
connector allocations, GPU width/slots, altered fan placement and full-system
power are not universally validated. Prices and stock are not supplied.

No exhaustive 5^8 combination test was run. Checks cover all record types and
representative builds plus meaningful failure paths. Browser visual testing was
not repeated in this data-only expansion; prior Computer Use was blocked from
identifying the browser URL. The user's running backend must be restarted to load
the new registry; no user-owned server was stopped or replaced during this task.

Only JSON supports model publication today. Mongo is a matching browsing/validation
snapshot, not live synchronization. New website options require editing and
publishing a computer model; expanding the catalog alone does not change a pinned
website model.
