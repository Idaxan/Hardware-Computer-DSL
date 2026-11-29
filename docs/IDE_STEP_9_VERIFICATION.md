# IDE Step 9 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

## Necessary checks

Python 3.11, existing environment; no packages installed.

1. `.\.venv311\Scripts\python.exe -m pytest tests/ide -q`:
   **110 passed, 0 failed, 1 existing Starlette/HTTPX deprecation warning, 23.24 s**.
   This includes four new real-catalog tests, all prior IDE cases and the updated
   configured-catalog assertion. The historical grammar prototype was not changed
   or rerun; these totals are IDE cases only.
2. Live import into `hardware_dsl.catalog_snapshots` on the authorized local MongoDB:
   new `real-hardware-v1` snapshot inserted and exported successfully.
3. A fresh connection initially found different snapshot hashes due to Windows
   newline normalization. The catalog is now LF, with a scoped Git attributes rule;
   the importer decodes bytes without newline conversion. Existing Mongo content
   was already LF and was not overwritten. Fresh-client comparison then confirmed
   matching IDs, all 18 domain records, revision and exact snapshot digest.
4. Repeating publication reported an identical existing revision and performed no insert.
   A separate live API check searched for `7600` and validated the three declared
   requirements through both real-json and real-mongo successfully. It used the
   existing in-process parser entry point to focus on catalog/validation integration;
   worker transport is covered by the unchanged IDE suite.
5. Added a focused regression for exact CRLF byte preservation at the import command
   boundary. Its first run exposed a non-subscriptable test double; correcting that
   double required no production change. Final focused run:
   `.\.venv311\Scripts\python.exe -m pytest tests/ide/test_real_catalog.py -q`:
   **5 passed, 0 failed, 1 existing warning, 1.33 s**. Do not add these five to the
   earlier 110: four overlap. A full 111-case rerun was not needed after this narrow fix.

The new checks cover all category counts, provenance coverage, semantic typing of
all 18 records, passing and deliberately failing declared constraints, API search
and detail, actual JavaScript picker/project codec/DSL generation, and insert-only
publication including conflicting-revision rejection. The editable project's zero
requirements are checked explicitly; it does not silently claim the DSL example's rules.

Protected integrity: all 12 recorded SHA-256 baselines matched. All 80 Phase 4 source
and test files matched phase4_checkpoint.zip byte-for-byte. Frozen grammar, PDFs,
AST and historical prototype remain unchanged.

## Limits and review

No fresh browser click-through was performed. Data/API and actual JavaScript
serialization checks do not verify DOM event wiring. Step 8's pending browser
reopen/final input-listener checks remain pending. No new interpreter, dependency,
commit, push, or freeze. This step stops before configuration/bundle authoring.

Only the listed properties were transcribed from linked manufacturer sources.
Missing fields, BIOS/QVL checks, power connectors, cooling and contextual clearance
remain outside this dataset. Sources can change; the sidecar records the check date,
but no full manufacturer pages/PDFs were copied into the repository. RAM/VRAM use
GiB and storage uses decimal GB. The type profile adds only the binary unit; it does
not establish product compatibility. The existing completion profiles are illustrative.

The examples are not a procurement recommendation or a complete validated build.
Future changes need a new snapshot revision and updated provenance. Source lookup
does not prove current stock, price or regional availability.
