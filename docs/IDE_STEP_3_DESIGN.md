# IDE Step 3 â€” catalog browsing

**AUTHORIZED â€” implementation/review in progress.**

Owner approved Step 2 and requested Step 3. Add authenticated, read-only catalog
categories, model search/detail and type/unit profile descriptions. No frontend or
new dependency. Existing DSL repository/AST/grammar contracts stay unchanged.

Use a separate IDE snapshot index: read configured JSON text or the Mongo adapter's
validated export, validate with JsonCatalogRepository, enumerate IDs from that same
snapshot text and resolve records through public get_model. Never access private
repository dictionaries or assume Mongo has one document per product. Whole-snapshot
loading is deliberate for this small catalog; cap JSON input at the existing 8 MiB
catalog size. This is not a scalable server-side search or hard memory guarantee.

Routes: GET /api/v1/catalogs/{catalogId}/categories; /models with optional category,
q, offset, limit; /model with required modelId query (supports arbitrary product ID
spelling without path semantics); GET /api/v1/type-profiles/{profileId} with optional
category. Product results have revision and snapshot SHA-256. Optional snapshot query
rejects changed catalog content with 409 so pagination cannot silently mix revisions.

Sort by exact model ID; exact case-sensitive category filter; case-insensitive literal
substring search over ID/name/manufacturer, never a regex or database expression.
Default page 20, maximum 100, nonnegative offset. Unknown resources/categories/models
404, malformed parameters 422, configured load failure 503. No paths or credentials
in responses. Return lossless projected specs and explicit schema/units; browsing is
not semantic or physical compatibility validation. Share admission with parse/validate.

Verify JSON/Mongo parity, search/pagination/filtering, detail/numeric precision, dynamic
categories, profile descriptions, unknown/invalid input, snapshot change, authentication
and read-only real HTTP use. Stop before Step 4's visual editor; document PowerShell use.
