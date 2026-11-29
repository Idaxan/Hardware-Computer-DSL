# Jastax website connection

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-23.**

The owner's repository was cloned from
https://github.com/Starkiller-06/Jastax-Technologies-DSL at
25d2b84cc1e54470c599e3352599950b7a080b85 to
integrations/Jastax-Technologies-DSL. It remains an independent Git checkout and
is excluded by the parent .gitignore; website changes are reviewed/committed there
separately. No pull/merge into the engine, commit, push or remote deployment.

Approved npm ci installed the existing locked dependencies (28 packages, audit
reported 0 vulnerabilities). No new packages or lockfile changes were introduced.

## Changes

- Vite server/preview adapter exposes only model read and selection validation.
  Loopback binding, pinned model/version and server-only DSL_TOKEN.
- Desktop Builder loads the actual published demo and invokes actual DSL checks.
  The product map is joined into the website's existing presentation.
- Stale validation replies are ignored; changes invalidate the visible result.
- Removed unconditional compatibility claims; demo prices/cart remain explicit.
  Laptop remains a labeled fixture because no published laptop was provided.
- Unsupported non-exactly-one groups fail explicitly in this initial frontend.
- Added adapter/mapping tests, real-engine local integration runner and startup guide.

Website files: vite.config.js; src/pages/BuilderPage.jsx and .css;
src/utils/publishedModel.js; server/dslBridge.js, dslBridge.test.js, liveCheck.js;
DSL_INTEGRATION.md and README integration link.
Parent files: .gitignore, this record, WEBSITE_INTEGRATION_DESIGN.md, documentation
links and status. No Python backend, engine, frozen grammar or model snapshots changed.

## Verification

- npm run build: passed.
- npm run lint: passed.
- node --test server/dslBridge.test.js: 2 tests passed. Covers operation allowlist,
  same-origin boundary, request-shape rejection, server token handling, actual
  publication DTO mapping and unsupported group cardinality.
- node server/liveCheck.js: built website preview -> adapter -> actual bounded
  Python DSL engine, model loading and passed/failed configurations. See final
  run result below. Uses temporary ports, unsaved token and existing read-only demo.

No real-browser visual acceptance is claimed for the React site in this milestone.
No commerce, production security or internet hosting is implemented. Static dist
hosting alone does not include the server adapter. Earlier IDE acceptance gaps
remain open; no approval/freeze is inferred from implementation.

## Start here

Follow [website startup instructions](../integrations/Jastax-Technologies-DSL/DSL_INTEGRATION.md).
Start the DSL on 8765, set the current token in the website terminal, run npm run
dev, then open http://127.0.0.1:5173/build/desktop. Test Standard and IncompatibleDemo.

Final liveCheck result: **PASS** for real model load and both engine validation outcomes.
All 12 protected hashes and 80 Phase 4 checkpoint files remain unchanged.

See the [complete website models user guide](WEBSITE_MODELS_USER_GUIDE.md) for publishing your own model and replacing the configured demo without changing React source.
