# IDE Step 6 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-19.**

Final run on Python 3.11.9/Windows: `pytest tests/ide -q` returned **93 passed,
one warning in 17.83 seconds**. All 88 existing IDE cases plus five new integration
cases executed. Node was available; no emitter cases skipped. The warning remains
the existing Starlette/HTTPX deprecation. No dependency changes.

The initial run stopped at collection because a new parametrized test omitted one
function argument. Corrected that test signature; the final suite passed. No claim
that the failed collection ran or verified the suite.

New checks:

- Two cases run the actual browser emitter into parse/validate API calls for a CPU
  and motherboard, proving no-rule draft success is distinct from explicit socket
  compatibility. Matching socket passes; mismatching socket fails. Both incomplete
  computers fail Complete mode. Requirement spans refer to the submitted source.
- Unicode plus CRLF source is parsed with Python; its real component span is passed
  to the actual JS selection helper and selects precisely the intended declaration
  from textarea-normalized text.
- Matching document ID/version is accepted; wrong identity, old version and missing
  identity are rejected. Shared export logic rejects busy, imported, dirty, pending,
  unparsed and mismatched-source states.
- Trailing newlines are rejected in component identifiers, numbers and units.

Existing coverage retained: real bounded worker parse and syntax errors; request/body
limits; worker admission; failure recovery; missing profiles; unavailable Mongo
configuration; sanitized diagnostics; repeated Constraints and rulesets; bundle
selections; dynamic categories; catalog reads and exact numeric values.

Integration semantic tests use the production in-process parser under TestClient to
avoid repeated worker startups. Existing test_service cases exercise the real bounded
worker. Node checks use the actual shipped JS modules, not a second serializer.
JavaScript syntax checks passed for all four functional scripts. Static-resource tests
cover the new workspace.js route and existing security headers. Git diff whitespace
check passed (only normal Windows line-ending notices).

No new live browser session or live Mongo verification in this step: Step 5's browser
create/edit/download/reopen evidence and Step 3's live Mongo evidence remain historical.
The selection test models documented textarea normalization; a new manual browser
highlighting test was not performed. Helper-level stale/export checks are not a full
DOM timing test. No broad benchmark or mobile/accessibility campaign was run.

Packaging checks passed: all 12 protected-file hashes matched and all 80 Phase 4
source/test files were byte-identical to phase4_checkpoint.zip. No frozen
specification, AST, engine or historical prototype is modified. Step 6 awaits review;
it is not frozen and no later step is authorized by these results.
