# Published models — API and usage

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

This implements the local model repository/API authorized by the owner. It does
not approve or freeze prior IDE steps or deploy a public e-commerce service.

## Where versions live

`data/published_models/demo-desktop/v1/` now contains a real synthetic demo:

```text
model.dsl        Authoritative computer definition and rules
catalog.json     Exact catalog snapshot
types.json       Exact type/unit profile snapshot
completion.json  Optional completion-profile snapshot
backend.json     Internal configuration referencing only these local files
definition.json  Website-facing computer/options projection
manifest.json    Identity, provenance, publication check and artifact hashes
```

Publishing stages files in the same parent directory, validates against those
copies, then renames the directory into place. The API never overwrites a version.
Source/catalog/profile edits afterward do not affect it. Versions survive server
restarts and do not require the IDE/browser to remain open. Back up the whole
version directory, not just model.dsl. The manifest and repository directory are
trusted server-owned files; hashes detect artifact corruption, not a hostile local
administrator rewriting both the files and their manifest.

Only JSON catalogs can be published initially, including managed-json revisions.
Mongo-backed publication, update/delete/archive and latest-version aliases are not
implemented. Use an explicit new integer version for revisions.

## Start and authentication

Save current IDE work and restart the backend with `.\Start-IDE.cmd` to register
the new routes. Connect the IDE using its current token as usual. API requests use
the same `X-DSL-Token` header. All publication/read/validation endpoints require it.

For a separate website, call this service from a trusted website backend/proxy.
Keep this token server-side: it also authorizes publishing and other IDE actions.
The browser frontend should call your website backend, which exposes only intended
customer operations. Do not put the IDE token in public JavaScript or relax the
current Origin policy to turn this local adapter into a public service. Separate
roles, hosting, transport security and deployment are future work.

## Endpoints

Base: `http://127.0.0.1:8765/api/v1/computer-models`

| Method/path | Behavior |
|---|---|
| POST /publish | Validate and create a new immutable model/version |
| GET /{id}/versions | List integer versions; empty list for an unpublished ID |
| GET /{id}/versions/{version} | Read projected model/options and referenced products |
| POST /{id}/versions/{version}/validate | Evaluate selections using pinned source/resources |

Model IDs use lowercase letters, digits and hyphens (1–64 characters); versions
are integers 1–1,000,000. The model and version identify the pinned catalog/profile
set. Consumers cannot override source, profiles, mode or catalog in validation.
Client file paths are never accepted.

## Inspect the saved demo now

Open PowerShell in the project folder. Read the server token without echoing it:

```powershell
$secureToken = Read-Host 'Current IDE session token' -AsSecureString
$credential = [System.Management.Automation.PSCredential]::new('local', $secureToken)
$headers = @{ 'X-DSL-Token' = $credential.GetNetworkCredential().Password }
$base = 'http://127.0.0.1:8765/api/v1/computer-models'

Invoke-RestMethod "$base/demo-desktop/versions" -Headers $headers
$model = Invoke-RestMethod "$base/demo-desktop/versions/1" -Headers $headers
$model | ConvertTo-Json -Depth 50
```

The response includes `id`, `version`, `catalogRevision`, `catalogSnapshot`,
`mode`, `completionProfileId`, `exampleSelections`, `publicationCheck`, `name`,
`modelType`, `fixedComponents`, `configurationGroups`, and `products` keyed by ID.
Options expose their bundle components and original property values. Product names,
categories and specifications come from the pinned catalog. Inline definitions
have null productId and retain their properties. No invented price/stock fields.

Numbers preserve engine precision: large integers use `{ "integer": "..." }`,
decimals use `{ "decimal": "..." }`, and DSL quantities in definition properties
use `{ "value": "...", "unit": "..." }`. See captured JSON rather than assuming
the earlier illustrative chat contract is identical to this implemented format.

## Validate selections

```powershell
$body = @{ selections = @{ Processor = @('Standard') } } | ConvertTo-Json -Depth 10
Invoke-RestMethod "$base/demo-desktop/versions/1/validate" `
  -Method Post -Headers $headers -ContentType 'application/json' -Body $body

$bad = @{ selections = @{ Processor = @('IncompatibleDemo') } } | ConvertTo-Json -Depth 10
Invoke-RestMethod "$base/demo-desktop/versions/1/validate" `
  -Method Post -Headers $headers -ContentType 'application/json' -Body $bad
```

The first returns `status: passed`; the second returns `status: failed` with the
CPU socket requirement failure. Both are HTTP 200 because evaluation completed.
Missing required choices fail at the configuration stage. The response preserves
the real engine's stage, diagnostics, requirements, instances and completion
status (`satisfied`, not an invented `passed` completion label).

The demo uses synthetic catalog data and an illustrative completion profile. The
IncompatibleDemo option is deliberately unsuitable so website error handling can
be exercised. A publication passes its nominated example selection; other choices
must still be validated. Passing is not manufacturer certification. The `commerce`
object always reports readyForCheckout false and price/stock not_checked.

## Publish your own version

Download DSL from the IDE after Apply & review. Use the exact computer name from
that source and server-registered catalog/profile IDs. For the supplied demo, a
complete request is in `data/examples/publish-desktop.request.json`.

```powershell
$request = Get-Content .\data\examples\publish-desktop.request.json -Raw | ConvertFrom-Json
$request.modelId = 'my-desktop'
$request.modelVersion = 1
# For your computer also replace source, computer, resource IDs and selections.
# $request.source = Get-Content 'C:\path\to\authored.dsl' -Raw
Invoke-RestMethod "$base/publish" -Method Post -Headers $headers `
  -ContentType 'application/json; charset=utf-8' `
  -Body ([Text.Encoding]::UTF8.GetBytes(($request | ConvertTo-Json -Depth 50)))
```

The request inherits documentId/documentVersion/source/computer/catalogId/
typeProfileId/completionProfileId/mode/selections from the existing validation API,
and adds modelId/modelVersion. Select `complete` with a matching profile when that
is the intended policy. Draft publication remains explicitly draft and may lack
a completion profile. The validation endpoint reuses the publication's fixed mode.

## Errors and scope

401: missing/wrong token. 422: malformed request, invalid source, rejected example
validation, unsupported catalog backend or invalid IDs. 404: missing version or
configured resource. 409: existing version or artifact integrity failure. Existing
body/source/resource limits, 429 busy responses and parser timeouts still apply.
The API returns structured diagnostics without local paths/credentials.

There is no IDE Publish button yet; publishing is through the API. No source PDF,
frozen grammar, AST or engine module changed. No dependencies, commits or deployment.
See [design](PUBLISHED_MODELS_DESIGN.md) and [verification](PUBLISHED_MODELS_VERIFICATION.md).

Actual captured responses:

- [Model and products](../data/examples/published-desktop.response.json)
- [Valid selection](../data/examples/published-desktop.valid.json)
- [Incompatible selection](../data/examples/published-desktop.invalid.json)
