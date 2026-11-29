# IDE Step 4 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-18.**

Python 3.11.9 on Windows: `pytest tests/ide tests/cli -q` returned **84 passed,
one warning in 15.25 seconds**. Seven new frontend HTTP cases plus the prior 77
IDE/CLI cases. The warning is the existing Starlette/HTTPX deprecation. No new
dependency, full-engine rerun or benchmark campaign was necessary. JavaScript
syntax checked separately with `node --check ide/frontend/app.js`.

Real browser checks against a temporary local server verified:

- Token connection, starter loading, nine fixed component cards and constraints.
- CPU property inspector, exact declaration selection in a read-only textarea,
  and catalog specification lookup from starter-json.
- Draft: eight passing requirements with profile_missing; Complete with
  illustrative-desktop: eight passing requirements and satisfied completion.
- File chooser loading the option example, ruleset/configuration cards, selecting
  SampleCPU in group __proto__, and one passing constraint.
- Changing selections/settings clears prior outcomes. A stale success notice found
  during inspection was fixed and the final code was rechecked in the browser.
- Invalid-file loading clears the prior projection, disables validation and presents
  SYN_UNEXPECTED_EOF at line 3. Clicking the diagnostic opens the source location.
- Desktop visual inspection and saved preview in ide/workspace-preview.jpg.

The first option fixture incorrectly combined Category and ModelRef; the engine
correctly rejected it with CONFIG_OPTION_MODE. Corrected to catalog-only mode and
the browser validation passed. No engine behavior was changed to accommodate it.

Port 8765 was already in use. QA used 8766 with a process-only extra allowed origin;
production retains its two fixed 8765 origins. The temporary server was stopped.
The pre-existing service was not stopped or replaced. Restart it to use the new UI.

Automated boundary tests cover public fixed assets and headers, protected example/API,
rejection of external/null/wrong-port origins, and unknown path protection. These are
HTTP tests, not automated browser tests. Browser evidence above is a manual tool-driven
smoke test. Not exhaustively verified: mobile layouts, assistive technology, large
browser documents, non-BMP highlighting, every bundle shape or ruleset-only documents.
Source conversion and source-backed fallbacks are implemented; do not treat them as
fully browser-tested. No new live Mongo run; Step 3 retains that evidence.

All 12 protected-file SHA-256 hashes matched the recorded baseline; all 80 Phase 4
source/test files were byte-identical to phase4_checkpoint.zip during packaging. No grammar, AST or engine changes.
Step 4 awaits owner review, is not frozen, and Step 5 has not begun.

## Follow-up — 2026-11-19

Owner reaffirmed Step 4 authorization. No source/test/frontend changes were needed:
all 97 source, test and ide files in the existing review ZIP matched the working
files byte-for-byte. All 12 protected hashes still matched. This follow-up changes
status/documentation only and refreshes the review package.

Focused rerun: `.venv311/Scripts/python.exe -m pytest tests/ide/test_frontend.py -q`
returned **7 passed, one existing warning in 1.54 seconds**. The sandboxed attempt
stalled without output and was stopped; the successful run used elevated execution
for the local TestClient checks. `node --check ide/frontend/app.js` also passed.
No dependency installation, new browser session or broader suite rerun. The 84-test
and browser results above remain dated 2026-11-18, not new results for this follow-up.
