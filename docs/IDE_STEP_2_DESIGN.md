# IDE Step 2 — semantic validation API

**IMPLEMENTATION AUTHORIZED — awaiting verification/review.**

The owner accepted Step 1 and authorized Step 2. Add POST /api/v1/validate, retaining
the existing parse/health/authentication/body limits. No new dependency, frontend,
catalog editing or grammar change. Do not commit without separate diff approval.

Request: documentId, documentVersion, source, computer, catalogId, typeProfileId,
optional completionProfileId, mode (draft default), selections (group -> string list).
Identifiers select server-configured entries, never request paths or database URIs.
Capabilities lists allowed IDs, backend/revision labels and profile IDs. Catalog
product browsing remains unavailable. Unknown IDs return 404; configured resource
loading failures return sanitized 503. Malformed request shape returns 422.

Server registry: data/ide/backend.json, or explicit HARDWARE_DSL_IDE_CONFIG set by
the server owner. Relative paths resolve against the configuration file. JSON catalogs
and Mongo snapshot revisions use the existing adapters; Mongo URI comes from a named
server environment variable. Per-request immutable snapshots; no cached mutable
domain state and no automatic import/fallback. Completion profiles are loaded by name.

Each validation uses the same AST identity across parse -> resolution -> typing ->
materialization -> evaluation. Return stage, diagnostics, mode, configured input IDs,
catalog revision, completion, instance identities, selected options and ordered
requirement outcomes with original spans. False requirements and runtime errors stay
distinct. HTTP 200 status passed/failed means the request was processed; draft passed
never means complete. Complete mode without a profile fails through the existing engine.

Parse and validate share one admission gate, including resource loading and report
serialization. Existing bounded parsing is mandatory; later semantic stages have no
hard runtime/memory bound. Preserve version echo and credential-safe operational errors.

Necessary checks: JSON starter draft and complete success; completion missing/mismatch;
unknown IDs; strict inputs; selection bundles; resolution/type failures; false/runtime
constraints; repeated blocks/rulesets; resource failure redaction; mixed-endpoint busy;
existing Step 1 and CLI regression tests; one real HTTP validation using local MongoDB.
Stop after Step 2 for review, before catalog browsing or visual frontend work.
