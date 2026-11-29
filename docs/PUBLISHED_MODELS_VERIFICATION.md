# Publication API verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

Python 3.11 necessary checks:

- `pytest tests/ide/test_published.py -q`: **4 passed**, 20.04 seconds.
  Real bounded parsing (not mocked), publication restart persistence, copied
  resource stability after upstream changes, valid/incompatible/missing selections,
  duplicate versions, artifact corruption, rejection cleanup, authentication and
  strict request fields. All test publications are temporary.
- `pytest tests/ide/test_frontend.py tests/ide/test_validation.py tests/ide/test_browsing.py -q`:
  **47 passed**, 5.38 seconds. Existing validation/browsing/frontend regressions.
- Each run emitted the existing Starlette/HTTPX deprecation warning; no new package
  installed. Total **51 tests passed, 0 failures** across these disjoint runs.

Separately, the actual API was invoked in-process through FastAPI TestClient using
a fresh nonpersisted token to publish data/examples/published-desktop.dsl as
demo-desktop v1 in the default repository. Real bounded engine results were
captured for Standard (passed) and IncompatibleDemo (failed). No live external HTTP
or separately hosted website is claimed tested. No MongoDB writes.

The source is a new derivative of the synthetic starter, with an intentionally
incompatible CPU option. Original starter files and historical fixtures are intact.
Publication passed complete mode under the existing illustrative desktop profile;
that profile and supplied rules are partial, not certification of real hardware.

Limitations: JSON publications only; explicit versions; no update/delete/latest,
public-role boundary, public deployment, website UI, IDE publishing button or
commerce integration. Source snapshots and metadata are trusted local files, not
cryptographically signed releases. Existing IDE browser/Mongo acceptance gaps stay
open. This milestone does not freeze any preceding step.

Integrity review: all 12 protected baseline hashes and 80 Phase 4 checkpoint
source/test files matched. Documentation links resolved. git diff --check passed
with pre-existing line-ending warnings.

Changed/created: src/hardware_dsl_ide/published.py and app.py;
tests/ide/test_published.py; data/examples/published-desktop.dsl,
publish-desktop.request.json and three captured responses;
data/published_models/demo-desktop/v1/ (seven publication files);
the three PUBLISHED_MODELS documents, AGENTS.md, README.md and documentation
index/integration/user-guide links.
