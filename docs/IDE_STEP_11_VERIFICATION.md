# IDE Step 11 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

Python 3.11, existing environment and Node runtime; no installation.

Command: `.\.venv311\Scripts\python.exe -m pytest tests/ide -q`

**148 passed, 0 failed, 0 skipped; one existing Starlette/HTTPX deprecation warning;
21.58 seconds.** This includes all existing IDE cases and 24 new rule-authoring
cases. The historical grammar prototype was unchanged and was not rerun. These
totals are IDE tests, not a claimed full engine-suite rerun.

New coverage uses the actual JavaScript project codec/emitter and Python parser:

- Version-3 exact save/open round-trip, version-1/2 compatibility, lossless downgrade
  when rules are removed, and preservation of explicit empty Constraints blocks.
- Multiple ordered blocks, reusable rulesets and repeated applications.
- Socket/capacity/power checks passing for both example options; changing the memory
  threshold makes Basic fail while Upgrade passes; all independent outcomes remain.
- Unit mismatch and missing references/rulesets produce Python validation diagnostics.
- All eight comparison operators parse; malformed references, raw-expression injection,
  unsupported operators, invalid numbers/Booleans/null values, unknown fields,
  empty/duplicate rulesets, CR and invalid Unicode are rejected by the editor schema.
- Failure messages with quotes/newlines/braces round-trip as data, not declarations.
- Actual rules-ui.js callbacks exercised with a DOM double: field updates, dirty
  notifications, repeated applies, pending-component guards, type switching and
  numeric-only unit controls. Static routes/security headers cover both new scripts.

Node syntax checks passed for rules.js and rules-ui.js. No browser rendering,
event-bubbling or manual file-dialog verification is claimed. The DOM double is not
a real browser; owner click-through remains a review limitation. Earlier browser
limitations remain recorded rather than silently marked resolved.

Guided forms intentionally cover comparisons and scalar/reference operands, not the
full expression grammar. No hardware compatibility evaluation was moved into JavaScript.
Passing declared requirements is not complete-build certification; profile_missing
remains visible in Draft mode. No new Mongo writes or dependency changes.

Final integrity: 12 protected SHA-256 baselines matched, and all 80 Phase 4 source/test
files matched phase4_checkpoint.zip byte-for-byte. Step 11 documentation links resolve;
git diff --check reported no whitespace errors. Review package: ide_step_11_review.zip,
with a SHA-256 manifest, excluding credentials, environments, caches, Git and older ZIPs.
No commit, push, freeze or Step 12 work was performed.
