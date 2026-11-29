# Published models and configurator API

**IMPLEMENTATION AUTHORIZED — 2026-11-21.**

Owner explicitly authorized API and published versions. This is a separate
integration milestone; prior IDE review limitations remain open.

Store immutable version directories under data/published_models/{slug}/v{integer}.
Stage source, JSON catalog, type/unit profile, optional completion profile, internal
registry configuration and manifest together; expose the directory via atomic rename
only after the nominated example selection passes real engine validation. Reject
duplicate versions. No update/delete/latest aliases in this initial API.

Copy resource bytes, hash all artifacts, and verify hashes before serving or validating.
Only JSON catalog publication initially; Mongo catalog mirroring remains separate.
Publication records the mode and example selections: a passing draft publication is
not a complete or commerce-ready computer and does not certify all combinations.
Customers supply selections only; source, profiles and mode come from the version.

Authenticated local endpoints under /api/v1/computer-models: POST /publish,
GET /{id}/versions, GET /{id}/versions/{version}, and POST
/{id}/versions/{version}/validate. Reuse gate, bounded parser, size limits, diagnostics,
lossless JSON projection and existing validation pipeline. Client paths are forbidden.
The separate website's backend calls this service; do not expose the IDE token in
public frontend code. No CORS relaxation/public deployment or role system here.

Acceptance: publish/load across app restart, preserved resource snapshots after
upstream changes, valid/invalid selections, duplicate version conflict, corruption
detection, strict/authenticated requests, and an actual bounded-parser end-to-end
run. Supply runnable PowerShell examples; no dependencies, frozen engine changes,
commit or deployment. No IDE publish button is required for this API milestone.
