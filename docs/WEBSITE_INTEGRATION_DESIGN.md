# Jastax website integration

**AUTHORIZED — 2026-11-23.**

Clone the owner's website as an independent Git repository under
integrations/Jastax-Technologies-DSL (excluded from the parent repository).
Baseline commit: 25d2b84cc1e54470c599e3352599950b7a080b85.

Connect the React/Vite desktop configurator to a pinned published model using a
local same-origin server adapter. Server-only DSL_TOKEN, DSL_MODEL_ID and
DSL_MODEL_VERSION select/authenticate the upstream. Expose only model GET and
selection validation POST; no publication/catalog mutation proxy. Bind loopback.
Dev/preview integration is not an internet deployment or authorization system.

Adapt actual product map/options into existing presentation. Replace unconditional
compatibility claims with real engine results, clear stale results on edits and
reject outdated replies. Prices/cart remain explicit demo features; no checkout
claim. Laptop remains an explicitly unvalidated fixture until separately published.
The current UI supports exactly-one groups; reject unsupported selection cardinality
instead of silently misrepresenting it. No frozen engine changes/new packages.

Tests: adapter route/security/request contract tests, DTO mapping, npm build/lint
if dependency installation is approved, and a local real-engine end-to-end check.
No commits, pushes or public deployment.
