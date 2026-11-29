# IDE Step 12 — catalog management

**IMPLEMENTATION AUTHORIZED. 2026-11-21.**

Edit a browser-local copy of a configured JSON/Mongo catalog. Provide category,
product and recursive specification forms, preserving exact numbers as strings in
a tagged editor tree. This transport is separate from frozen catalog schema 1.
No JavaScript numeric coercion or raw JSON editing is needed.

Authenticated load, review and publish endpoints use the existing request gate.
Review validates shape and optionally the selected type/unit profile, returns a
change summary and exact JSON text/hash. Publish revalidates the same document and
base snapshot, checks the reviewed hash, and creates a new named JSON revision
under the server-owned managed_catalogs directory beside backend.json. Existing
revisions cannot be replaced. Download also provides a portable schema-1 catalog.

Managed JSON revisions appear in the normal picker immediately and after restart.
A separate explicit action mirrors a published revision to the existing configured
real-mongo target (URI stays server-side), using the existing insert-only adapter.
Mongo failures must leave the published JSON available and report failure clearly.
Managed Mongo aliases may report unavailable until mirrored. No write to base
catalogs, private configs, source fixtures, frozen grammar or AST.

Editor operational limits: 256 KiB catalog text/editor document, 200 products,
100 categories, 16 value levels and 10,000 value nodes. Existing HTTP body limit
remains 1 MiB. Unknown/stale resources, invalid shapes, precision loss, duplicate
keys and revision conflicts fail explicitly. No automatic new manufacturer claims;
source verification and updating provenance are the owner's review responsibility.

Necessary tests: exact number/nested value round-trip, review and type failures,
stale/edited review rejection, new JSON persistence and restart discovery,
unchanged originals, duplicate revisions, insert-only Mongo mirroring/failure,
authentication/path boundaries and UI handlers. No new dependencies. Stop before
Step 13 usability/release work.
