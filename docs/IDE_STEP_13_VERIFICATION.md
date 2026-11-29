# IDE Step 13 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

## Automated checks

`.\.venv311\Scripts\python.exe -m pytest tests/ide -q`:
**170 passed, 0 failed, 0 skipped, 1 existing Starlette/HTTPX deprecation warning,
27.43 seconds**, on Python 3.11. Five new cases cover check-only startup, generated
and configured tokens, startup errors, and the complete publication-to-validation
journey. Previous rule/configuration/catalog cases remain included; do not add
historical step totals to this run.

The journey publishes only in a pytest temporary directory, discovers/searches that
revision, uses the actual JavaScript picker and project codec to save/reopen a
computer, then invokes the real production bounded parse and validation API. It
does not monkeypatch the parser. Profile_missing remains explicit. No user catalog
or MongoDB data was written by these checks.

## Startup and live HTTP

Start-IDE.ps1 -Check ran successfully in the restricted execution view. The host
execution view correctly reported port 8765 already occupied. Initial HTTP attempts
reached that existing service and returned 401 for the temporary test token; these
were not successful tests of the new process. Process-only diagnostic instrumentation
confirmed no authentication logs from the owned startup attempt. No tokens were
printed in tool output or saved to files, and no existing service was stopped.

A separate owned Uvicorn process was then launched on a dynamically selected free
loopback port. Direct HTTP checks passed for health, capabilities, public frontend
assets, rejection of missing authentication, and real bounded validation of
data/real_hardware/desktop.dsl: three declared requirements passed. The owned server
was stopped afterward. This verifies the backend over real HTTP, not browser UI
rendering or the default-port listener already running on the user's machine.

The launcher preserves loopback binding, one worker and disabled access logs in its
tests. No browser is launched and no software is installed by Start-IDE.ps1.

## Owner acceptance items still open

- In an actual browser, restart using the new launcher, connect, add a catalog
  component, Apply/Validate, save a project, reopen it, and validate again.
- Try Basic/Upgrade choices and the 8-to-16 GiB rule change described in the guide.
- Review catalog edits and publish a deliberately chosen new JSON revision; reload
  the picker and verify the product. Test Mongo mirroring only with a revision the
  owner intends to retain. The new mirror endpoint has automated test-double coverage,
  not a fresh live Mongo run. Step 9's live Mongo evidence remains separate.
- Check layout/readability and browser file dialogs at the user's normal screen size.

These items keep the result a local review candidate. DOM-double tests and HTTP
asset delivery do not close browser acceptance. No claim of standalone installation,
public deployment, manufacturer certification or frozen release is made.

No frozen grammar/AST/engine changes, dependency installation, commit, push or freeze.
No later milestone was started.

## Integrity and review package

All 12 protected baseline hashes matched, and all 80 engine source/test files in
the Phase 4 checkpoint remained byte-for-byte unchanged. New guide and Step 13
documentation links resolved; git diff --check passed (existing line-ending
warnings only). The review package is ide_step_13_review.zip in the project root,
with a SHA-256 manifest, current source/tests/documentation and the startup script.
Environments, caches, Git metadata, secrets and nested review archives are excluded.

## Startup follow-up verification (2026-11-21)

- New Start-IDE.cmd --check passed, including invocation from outside the checkout
  (exit 0). An invalid argument returned exit 2 as expected. No execution policy
  change or dependency installation was needed.
- Focused Python 3.11 run: tests/ide/test_release.py — 5 passed, 1 existing
  Starlette/HTTPX warning, 2.98 seconds. The restricted run stalled after four
  cases and was interrupted; the unrestricted rerun completed successfully.
  The earlier 170-test full-suite result above is historical, not a new full run.
- Browser window enumeration succeeded, but both Edge state-inspection attempts
  failed with “unknown or expired node_repl continuation.” No browser clicks,
  typing, catalog publication or Mongo writes were performed. Browser and live
  mirror acceptance remain open. Edge is not an IDE requirement.
- README, the user guide and Step 13 design/implementation records now describe
  the .cmd entry point. The review ZIP was refreshed with this launcher and records.

Status remains IMPLEMENTED — AWAITING OWNER REVIEW; no freeze, commit or next step.
