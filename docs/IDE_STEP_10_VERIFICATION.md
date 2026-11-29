# IDE Step 10 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

Python 3.11 with existing Lark, pytest, FastAPI and Node tooling. No installation.

- Full IDE regression: `.\.venv311\Scripts\python.exe -m pytest tests/ide -q`:
  **123 passed, 0 failed, 1 existing Starlette/HTTPX warning, 14.89 seconds**.
- Added one UI callback/guard smoke test after that run. Focused final run:
  `.\.venv311\Scripts\python.exe -m pytest tests/ide/test_config_authoring.py -q`:
  **13 passed, 0 failed, 1 existing warning, 2.83 seconds**. Twelve overlap with
  the earlier full suite; do not sum the totals. No production change followed the
  full run. A full 124-case rerun was unnecessary for the added test alone.
- Node syntax checks for config.js and config-ui.js passed. Source generation uses
  actual JavaScript modules and the Python production parser. Existing version-1
  project, fixed authoring, catalog and API tests passed unchanged in behavior.

New cases verify version-2 round-trip, AST configuration names, quantities/prefixes,
unknown fields, duplicate/reserved names, zero/fractional quantities, bounds, empty
bundles, invalid Unicode/CR text, optional groups, required selections, too many
selections, and active instance collisions. The supplied Basic choice materializes
three instances; Upgrade materializes five, including RAM_1, RAM_2 and Disk_1.

The real config-ui.js handlers were exercised with a small DOM double: group creation,
selected-product insertion, quantity editing, dirty notifications, pending-component
guards, independent option copies, stale catalog selection protection and group removal.
This is not a browser rendering/event-bubbling test. No fresh browser click-through
or responsive-layout verification was performed; those remain owner review checks.
Step 8's browser reopen/final input-listener limitation is not silently closed.

Version 2 changes only the editor document format. The DSL, AST and engine contracts
remain unchanged. Unknown product IDs and hardware meaning still belong to Python
validation. No compatibility filtering or full-build certification is claimed.

Final integrity check: all 12 recorded protected SHA-256 baselines matched; all
80 Phase 4 source/test files matched phase4_checkpoint.zip byte-for-byte. Step 10
documentation links resolved and git diff --check reported no whitespace errors.
Review package: ide_step_10_review.zip, with a SHA-256 manifest; environments,
credentials, Git metadata, caches and older ZIPs are excluded.
