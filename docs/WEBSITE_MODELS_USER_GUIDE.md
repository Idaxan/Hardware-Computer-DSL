# Complete guide: author, publish and display computer models

**Current implementation guide — 2026-11-23.**

## 1. What currently works

There are two separate projects:

| Project | Location | Role |
|---|---|---|
| DSL engine, IDE and publication API | C:\Users\IAN\Documents\ComputerHardwareDSL | Authors, stores and validates computer definitions |
| Connected website checkout | C:\Users\IAN\Documents\ComputerHardwareDSL\integrations\Jastax-Technologies-DSL | Displays a published computer and submits customer selections |

Use this connected checkout. Changes have NOT been pushed to GitHub. Another clone,
an older running website process or a deployed copy may still show the original
hardcoded desktop example.

The current desktop page fetches JSON from the API; it does not import the old
data/device_example.txt fixture. It defaults to demo-desktop v1 because that model
is configured as the server fallback. Its hardware is synthetic even though the
connection and validation are real. The laptop page still uses laptopDslData.
Prices and cart are labeled demonstrations and are not linked to catalog pricing.

## 2. How the connection works

```text
IDE -> export authored.dsl -> publication API -> immutable version directory

Website browser -> website server adapter -> Python publication API
                <- model JSON / results   <- pinned source + catalog + profiles
```

The IDE is an editor. The Python server owns published data. The website server
selects a model/version and holds the API token privately. The browser receives
product/options JSON and sends only customer selections.

| Browser-facing endpoint | Python endpoint used by the website server |
|---|---|
| GET /api/configurator/model | GET /api/v1/computer-models/{id}/versions/{version} |
| POST /api/configurator/validate | POST /api/v1/computer-models/{id}/versions/{version}/validate |

Publishing uses POST /api/v1/computer-models/publish from the IDE's confirmed
**Validate & publish** flow or a trusted local terminal. It is deliberately NOT
exposed through the website adapter. See [the button guide](IDE_PUBLISH_BUTTON.md).

## 3. Start the Python server — terminal A

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
.\Start-IDE.cmd
```

Keep this terminal open. Copy its generated session token when needed, without
posting it in chats, screenshots or Git. If the port is occupied, use the existing
current server or stop it with Ctrl+C in its own terminal. Do not start two on 8765.

If you already set HARDWARE_DSL_IDE_TOKEN, the server uses that value instead of
printing a new one. A generated token changes on restart.

Open http://127.0.0.1:8765 for the IDE and connect with the token.

The standard launcher now supplies the local Mongo URI when no custom configuration
or URI is set. Check catalog access with `.\Start-IDE.cmd --check-mongo`; see
[Mongo connection troubleshooting](MONGO_CONNECTION_FIX.md). This does not change
the immutable catalog snapshot used by published computer versions.

## 4. Configure API access — terminal B

Start from the DSL project folder:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$secureToken = Read-Host 'Paste the current DSL server token' -AsSecureString
$credential = [System.Management.Automation.PSCredential]::new('local', $secureToken)
$headers = @{ 'X-DSL-Token' = $credential.GetNetworkCredential().Password }
$base = 'http://127.0.0.1:8765/api/v1/computer-models'

Invoke-RestMethod "$base/demo-desktop/versions" -Headers $headers
$model = Invoke-RestMethod "$base/demo-desktop/versions/1" -Headers $headers
$model | Select-Object id, version, name, catalogId, catalogRevision
```

Opening the Python API address in a normal browser tab does not attach the token
and returns IDE_UNAUTHORIZED. Use these commands, or the website's own adapter.
The base path by itself is not a complete endpoint.

## 5. Run the connected website — terminal B

The dependencies were already installed with permission. Use npm.cmd to avoid the
PowerShell npm.ps1 execution-policy error; no policy changes are needed.

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL\integrations\Jastax-Technologies-DSL
$env:DSL_TOKEN = $headers['X-DSL-Token']
$env:DSL_BASE_URL = 'http://127.0.0.1:8765'
$env:DSL_MODEL_ID = 'demo-desktop'
$env:DSL_MODEL_VERSION = '1'
npm.cmd run dev
```

Open http://127.0.0.1:5173/build/desktop. The website should show the published
model name Starter and a Processor choice. Standard passes its declared checks;
IncompatibleDemo fails the CPU socket rule. Click Validate configuration to check.
Changing options clears old validation results. Checkout remains disabled by the
backend's commerce policy; the website demo cart does not create an order.

Keep terminal B running. Ctrl+C stops the website, not the Python backend. If the
DSL token changes, update DSL_TOKEN and restart the website server.

## 6. Confirm the website is loading server data

In the browser, visit http://127.0.0.1:5173/api/configurator/model. This should return
JSON with id demo-desktop and version 1. The website adapter attaches the secret
upstream; the browser does not need to receive or send that token.

Alternatively, use terminal C:

```powershell
$web = 'http://127.0.0.1:5173/api/configurator'
$served = Invoke-RestMethod "$web/model"
$served | Select-Object id, version, name, catalogRevision
$body = @{ selections = @{ Processor = @('Standard') } } | ConvertTo-Json -Depth 10
Invoke-RestMethod "$web/validate" -Method Post -ContentType 'application/json' -Body $body
```

In browser Developer Tools, Network should show /api/configurator/model and, after
validation, /api/configurator/validate. No X-DSL-Token should appear on those browser
requests. You should no longer see an unconditional “100% matched” claim.

## 7. Publish a second model: repeatable practice example

Stop the website with Ctrl+C in terminal B and return to the DSL folder. The
headers/base variables from section 4 remain in that PowerShell session.

This exercise republishes the synthetic starter under a new publication identity;
it does not turn it into real manufacturer-verified hardware.

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$request = Get-Content .\data\examples\publish-desktop.request.json -Raw | ConvertFrom-Json
$request.modelId = 'my-desktop'
$request.modelVersion = 1
$body = [Text.Encoding]::UTF8.GetBytes(($request | ConvertTo-Json -Depth 50))
$published = Invoke-RestMethod "$base/publish" -Method Post -Headers $headers `
    -ContentType 'application/json; charset=utf-8' -Body $body
$published | Select-Object id, version, name, catalogRevision
```

Successful publication creates data/published_models/my-desktop/v1/. The original
demo-desktop/v1 remains untouched. Repeating the same identity/version returns 409;
use a new version rather than editing the saved directory.

## 8. Replace that example with your IDE-authored computer

1. In the IDE, create/open a computer project. Select the appropriate Active catalog.
2. Add components, options and explicit compatibility rules. For this website,
   configuration groups must currently have minSelections=1 and maxSelections=1.
3. Apply & review. On Validation, choose type/unit profile, mode and any completion
   profile, select your example options, and validate. Fix reported errors.
4. Save project to preserve editable work. Download DSL to obtain the source for
   publication. Project JSON and published-model JSON are different formats.
5. Set the publication request fields to match your exported computer exactly.

The following is a template: replace the marked values with your actual names,
resource IDs and choices before sending it. Do not leave the demo's Processor
selection when your computer defines a different group.

```powershell
$sourcePath = Read-Host 'Full path to your downloaded authored.dsl'
$request = @{
    documentId = 'authored.dsl'
    documentVersion = 1
    source = Get-Content -LiteralPath $sourcePath -Raw -Encoding UTF8
    computer = 'MyComputer'                 # Exact name inside Desktop "..."
    modelId = 'my-real-desktop'             # Website/publication ID, not DSL name
    modelVersion = 1
    catalogId = 'real-json'                 # Match IDE catalog
    typeProfileId = 'real-types'            # Match IDE profile
    completionProfileId = $null            # Or a registered matching profile ID
    mode = 'draft'                         # Use complete with an appropriate profile
    selections = @{}                       # Add your required group/option choices
}
# Example only: $request.selections = @{ MemoryChoice = @('Basic') }
$body = [Text.Encoding]::UTF8.GetBytes(($request | ConvertTo-Json -Depth 50))
$published = Invoke-RestMethod "$base/publish" -Method Post -Headers $headers `
    -ContentType 'application/json; charset=utf-8' -Body $body
```

To inspect available resource IDs:

```powershell
$caps = Invoke-RestMethod 'http://127.0.0.1:8765/api/v1/capabilities' -Headers $headers
$caps.validationOptions | ConvertTo-Json -Depth 10
```

JSON catalogs, including managed-json revisions, are supported for publication.
Mongo-backed publication is not implemented. For custom products, publish a JSON
catalog revision first, then use its registered alias when publishing the computer.
Catalog edits and computer projects must be saved separately.

The publisher checks the nominated selection. A failed selection rejects the
publication; successful publication does not prove every combination is compatible.
Draft mode may return profile_missing: that is not proof of build completeness.

## 9. Tell the website which model/version to serve

No React source change and no new endpoint is needed for one published desktop.
In terminal B, while Vite is stopped:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL\integrations\Jastax-Technologies-DSL
$env:DSL_MODEL_ID = 'my-desktop'  # Or my-real-desktop after successful publication
$env:DSL_MODEL_VERSION = '1'
npm.cmd run dev
```

Refresh /build/desktop and inspect /api/configurator/model. Both now use that
publication. The browser cannot override these server-controlled values.

To release revised hardware/rules, publish modelVersion 2, check it, then set
DSL_MODEL_VERSION to '2' and restart Vite. Version 1 still exists. Roll back by
selecting '1' again. Publication snapshots include source, catalog and profiles;
editing the original catalog does not change an already published model.

## 10. What needs implementation for multiple models or laptops?

The present website serves one configured desktop publication. It does not yet
have a model directory page or customer-selectable publication routes.

For a larger website, a separate milestone should add:

1. A website-server allowlist mapping storefront slugs to published IDs/versions.
2. GET /api/configurator/models for the allowed storefront entries.
3. Model-specific read/validate endpoints that resolve through that allowlist.
4. Product cards and routes that use those entries, replacing the laptop fixture.
5. Checkbox/multiple-choice controls for broader selection limits if needed.

Those routes are proposals, not implemented endpoints. Keep publishing restricted
to trusted administration. Do not expose a generic proxy or accept arbitrary
Python API paths from customer requests.

## 11. Prices, stock and public hosting

DSL validation does not supply current prices, inventory or payments. Replace
demo price maps with a commerce service keyed by productId. Checkout must verify
current price/stock and the selected model version server-side.

Currently both services run on your laptop. The adapter deliberately accepts only
local HTTP loopback as its upstream. Uploading dist/ to static hosting alone will
not deploy the API. A public website cannot call your laptop's 127.0.0.1.

Public deployment requires a production website backend, private DSL service,
persistent model repository, separate administration/customer permissions, TLS,
deployment secrets and request controls. The bounded parser currently requires
Windows; do not assume a Linux-only host will run it unchanged. The IDE token is
privileged and must never be shipped via VITE_* variables, JavaScript or Git.

## 12. Troubleshooting and verification

| Symptom | Check |
|---|---|
| npm.ps1 scripts disabled | Use npm.cmd run dev/build/lint |
| Same old example | Use the integrations checkout, inspect /api/configurator/model, set ID/version and restart Vite |
| Laptop remains unchanged | It is still a fixture, independent of desktop configuration |
| IDE_UNAUTHORIZED | Use the currently running Python server's token; restart Vite after updating DSL_TOKEN |
| 404 model | Verify the exact ID/version with the Python versions endpoint |
| 409 publish | Version already exists; publish the next integer version |
| 409 integrity failure | Do not edit publication artifacts; restore a known backup and investigate |
| 422 publish | Inspect diagnostics/details; validate matching source/profiles/selections in IDE |
| Unsupported group cardinality | Current website supports exactly-one groups only |
| 429 busy | Let the current operation finish, then retry |
| 502/503 adapter | Check backend availability, token and server environment |

Necessary developer checks, from the website folder:

```powershell
npm.cmd run build
npm.cmd run lint
node --test server/dslBridge.test.js
node server/liveCheck.js
```

liveCheck starts isolated local servers against the existing demo; it does not
publish/edit data. Its current checks expect demo-desktop v1, so run from a terminal
without custom DSL_MODEL_ID/DSL_MODEL_VERSION overrides (or set them to that demo).
Existing integration evidence is in [WEBSITE_INTEGRATION.md](WEBSITE_INTEGRATION.md).
This guide introduces no new API or GUI feature and does not publish another model.
