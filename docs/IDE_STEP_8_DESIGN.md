# IDE Step 8 — catalog picker

**IMPLEMENTATION AUTHORIZED; implemented for review. 2026-11-20.**

Following project persistence, add a visual picker backed by the existing Step 3
catalog APIs. Users should be able to find a product and populate a new component
without manually copying its category and ModelRef ID.

Proposed workflow:

1. Choose the configured catalog (JSON or MongoDB).
2. Load registered categories and filter/search paginated product summaries.
3. Select a product and inspect its specifications.
4. Choose a local component instance name and add it to the authoring draft.
5. Apply, validate and save the project through existing controls.

Keep reusable product IDs distinct from local instance names. Category values come
from catalog data, never a hardcoded lexer list. Reuse existing authenticated APIs;
the browser does not connect to MongoDB. Preserve pending form edits and reject
duplicate instance names. Changing catalogs clears stale results/selections. Missing
MongoDB or unavailable snapshots should show an actionable error without losing drafts.

No catalog writes, real-product data ingestion, schema changes, dependency installation,
new compatibility rules or automatic claim of compatible hardware. Existing project
format stores the resulting ModelRef property without requiring a format migration.

Acceptance: search/filter/page results; inspect and add a product; correct category,
instance name and ModelRef after Apply/save/reopen; protect pending edits; handle
catalog changes/unavailability; necessary focused API/UI checks only. Document results
and stop for review before configuration/bundle authoring or any later step.
