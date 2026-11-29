# Confirmed computer publication from the IDE

2026-11-26 — implemented, awaiting owner review.

Design: Validate & publish uses the applied source, selected computer, catalog,
profiles, mode and options. Validation must pass before a confirmation dialog
opens. The owner chooses a publication ID/version and confirms the exact payload.
Draft/source/selection changes invalidate confirmation. Publication uses the
existing authenticated endpoint, which revalidates pinned data and rejects existing
versions. No overwrite, automatic website switch, or public deployment is added.

The current API supports JSON catalogs only. Draft completion limitations and
the fact that only nominated selections were checked remain visible. The browser
uses its existing session token; no extra credential input or persistent token storage.

Verification: focused frontend callback checks and existing publication API tests.
No real publication is created by implementation tests.

## Use

Save open browser projects, restart the backend with `.\Start-IDE.cmd`, then
refresh/reconnect the IDE. Open/apply your project and choose the desired validation
settings/options. Click **Validate & publish**. It runs validation; only a passing
result opens confirmation. Enter a lowercase model ID and a positive new version,
review the summary, then click **Confirm & publish version**.

The button uses the existing in-memory token and actual DSL computer/group/option
names. Nothing is published until confirmation. Cancellation sends no publication.
The success message gives the local folder and website environment settings.
For the user's example, `idaxan-computer` version 1 is a suitable publication ID;
the DSL name stays `IdaxanComputer` and selections keep their exact case/spelling.

Website startup still requires setting DSL_MODEL_ID, DSL_MODEL_VERSION and the
server-side DSL_TOKEN, then restarting Vite. Publication does not automatically
change a running website. Editing a published model requires a new version.

## Verification and files

Python 3.11: `pytest tests/ide/test_frontend.py tests/ide/test_published.py
tests/ide/test_validation.py -q` — **38 passed**, zero failed. One pre-existing
HTTPX/Starlette deprecation warning. JavaScript syntax checks passed.

The callback test exercises failed validation, explicit confirmation, exact names,
changed settings/unapplied drafts, JSON-only catalogs, invalid version input, and
duplicate-version feedback. Publication API tests use temporary repositories and
the real bounded parser. Callback checks use a DOM double, not a rendered browser;
visual acceptance of the new dialog remains pending.

Added `ide/frontend/publish-ui.js`, its public static asset route, a confirmation
dialog and compact summary styling. Shared app code captures passing validation
payloads and invalidates them on edits; publication errors with structured details
are now handled without treating those details as an array. Updated frontend tests,
added `tests/ide/publish_ui_smoke.cjs`, and revised the tutorial/documentation index.
No catalog, actual publication, dependency, grammar or AST contract was changed.
No commit, freeze or public deployment performed.
