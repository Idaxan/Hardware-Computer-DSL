# IDE Step 4 — read-only visual workspace

**IMPLEMENTATION AUTHORIZED; owner review pending.**

Authorization reaffirmed on 2026-11-19: "Approved, continue with the step 4,
document it and explain what change." The existing implementation is retained;
see IDE_STEP_4_IMPLEMENTATION.md for the Step 3-to-4 comparison and usage.

Owner approved Step 3 and authorized the next step. Deliver a local browser view
of existing DSL, not visual authoring. Buildless HTML/CSS/JS under ide/frontend uses
the existing FastAPI server; no new dependencies. React/React Flow remain a future
option for authoring, not required for this read-only projection.

Public static shell at / with fixed JS/CSS routes. Existing API still requires the
session token. Permit only the two fixed local origins http://127.0.0.1:8765 and
http://localhost:8765; reject others. No wildcard CORS, cookies, token URL or persistent
browser token storage. Add authenticated fixed starter-example endpoint; never expose
arbitrary server file reads. Serve CSP/nosniff/no-store headers for UI assets.

Workspace: connection form, source-file load/starter buttons, catalog/type/profile
choices, computer selector, hierarchical component/configuration cards, selectable
source spans and property inspector, validation outcomes and completion summary.
Read-only source; controls select options and validate but never rewrite/save DSL.
Render all constructs (including constraints/rulesets) with source-backed inspector;
do not imply arbitrary graph wiring semantics. Distinguish declared syntax from
materialized instances. Browsing catalog details is optional by explicit action.

One UI operation at a time; disable dependent controls while busy. Version loaded
documents, discard outdated responses, invalidate results on settings/selection changes.
On invalid loaded source, clear projection instead of presenting stale cards as valid.
Convert Unicode character offsets to UTF-16 textarea indexes for highlighting.
Use textContent for source/user-controlled values. No innerHTML from DSL/catalog.

Acceptance: real browser connection, starter projection and draft/complete validation,
local invalid-file diagnostics, component/source inspection, configuration selection,
safe text rendering, auth/origin/static path tests and existing API regression suite.
Stop before Step 5 editing/code generation, commit or freeze.
