# IDE Step 2 — validation backend and usage

**COMPLETE AND APPROVED. See IDE_STEP_2_APPROVAL_RECORD.md.**

This records Step 2 scope. Step 3 now adds read-only catalog browsing; see its guide.

Step 1 parsed syntax. Step 2 adds **POST /api/v1/validate**, which checks the selected
computer through the complete existing semantic pipeline. The visual frontend and
catalog browsing are still not implemented. No new dependencies were required.

## What changed

- `src/hardware_dsl_ide/models.py`: strict validation-request model and nested report projection.
- `registry.py`: server-owned catalog/type/completion profile registry, JSON/Mongo loading.
- `validation.py`: composes existing resolver, typechecker, materializer and evaluator.
- `app.py`: validation route, shared parse/validation admission, configured choices in capabilities.
- `data/ide/backend.json`: starter resource aliases; contains no credentials.
- `tests/ide/test_validation.py`: 22 new cases; Step 1 capabilities assertions updated.

All `src/hardware_dsl/` engine modules and frozen specifications remain unchanged.
IDE Steps 1/2 are saved on disk but not committed; Phase 4 commit is `65a3c85`.

## How a request works

```mermaid
flowchart LR
    Request[JSON source and selections] --> Parse[Bounded parsing]
    Parse --> Registry[Load configured catalog and profiles]
    Registry --> Resolve[Resolve ModelRef and names]
    Resolve --> Types[Validate properties and units]
    Types --> Materialize[Materialize selected instances and check completion]
    Materialize --> Constraints[Evaluate all requirements]
    Constraints --> Response[JSON result with stage, diagnostics and outcomes]
```

The same AST object passes through all stages, preserving provenance. Stop at a failed
prerequisite stage; do not evaluate partially resolved/typed hardware. The server loads
a fresh immutable catalog snapshot per request. MongoDB remains read-only.

## Run it step by step

Open terminal A in the project root:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token, at least 32 ASCII characters'
# Optional: required only if you will select starter-mongo
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://localhost:27017'
.venv311/Scripts/python.exe -m hardware_dsl_ide
```

Leave terminal A running. If the previous server is still running, stop it with Ctrl+C
and restart it so it loads Step 2. Do not start a second server on the same port.

In terminal B:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$token = Read-Host 'Enter the same token'
$headers = @{ 'X-DSL-Token' = $token }
$caps = Invoke-RestMethod http://127.0.0.1:8765/api/v1/capabilities -Headers $headers
$caps.validationOptions | ConvertTo-Json -Depth 10
```

You should see the allowed choices:

| Request field | Configured values |
|---|---|
| catalogId | starter-json, starter-mongo |
| typeProfileId | starter-types |
| completionProfileId | illustrative-desktop, illustrative-laptop, or null |

`validate` capability is now true on Windows; `catalog` remains false because product
browsing is not implemented. Availability lists registered choices, not proof that a
MongoDB server is currently reachable. Backend credentials/paths are never listed.

Prepare a draft-validation request:

```powershell
$request = @{
    documentId = 'starter.dsl'
    documentVersion = 1
    source = Get-Content data/starter/desktop.dsl -Raw -Encoding utf8
    computer = 'Starter'
    catalogId = 'starter-json'
    typeProfileId = 'starter-types'
    completionProfileId = $null
    mode = 'draft'
    selections = @{}
}
$body = $request | ConvertTo-Json -Depth 20
$result = Invoke-RestMethod http://127.0.0.1:8765/api/v1/validate -Method Post -Headers $headers -ContentType 'application/json; charset=utf-8' -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
$result.status
$result.completion
$result.requirements | Select-Object occurrence,status,message
```

Expected: status passed, completion profile_missing, nine instances and eight passing
requirements. **Draft success does not mean the computer is complete.**

For complete mode, change these fields and repeat the `$body` and `$result` commands:

```powershell
$request.documentVersion = 2
$request.mode = 'complete'
$request.completionProfileId = 'illustrative-desktop'
```

Expected: passed with completion satisfied. This only establishes the supplied
illustrative profile and declared rules, not every physical compatibility requirement.
If you omit the profile in complete mode, the configuration stage fails.

To use MongoDB, set `$request.catalogId = 'starter-mongo'` and resend. The URI must be
set in **terminal A before server startup**; setting it in terminal B will not change
the server's environment. Both starter aliases label revision starter-samples-v1;
the JSON revision label is operator-assigned, not a content hash.

For Config groups, selections maps group names to arrays of option names, for example
`@{ Memory = @('DualKit') }`. Use names actually declared in your source. The starter
computer uses fixed components and therefore an empty selections object.

## Demonstrate an incompatibility without changing a file

```powershell
$request.source = $request.source.Replace('sample-cpu-a6', 'sample-cpu-b8')
$request.documentVersion = 3
$body = $request | ConvertTo-Json -Depth 20
$result = Invoke-RestMethod http://127.0.0.1:8765/api/v1/validate -Method Post -Headers $headers -ContentType 'application/json; charset=utf-8' -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
$result.status
$result.requirements | Where-Object status -eq 'failed'
```

Expected: failed, with one ordinary requirement failure: CPU socket mismatch. To reset,
reload source with Get-Content. Synthetic products remain development examples.

## Interpret the response

Every processed request echoes documentId/documentVersion. Validation reports mode,
computer, selected catalog/profile IDs, catalogRevision, stage and diagnostics. After
successful materialization it also reports completion, instance identities, selected
options and ordered requirements (including source/application spans and rounding).

- HTTP 200 / passed: requested scope passed; inspect completion and mode.
- HTTP 200 / failed: resolution, typing, configuration or requirements failed.
- HTTP 200 / invalid: source syntax failed at stage parse.
- False requirements carry the DSL else message. Evaluation errors have diagnostics;
  they are not falsely converted into Boolean failures. Independent outcomes continue.
- Unknown configured ID: HTTP 404. Configured file/schema/database unavailable: 503,
  with sanitized error. Neither is a fabricated hardware compatibility failure.
- Bad request: 422; missing/wrong token: 401; Origin: 403; size: 413; busy: 429.
  Existing Step 1 operational/parser error mapping still applies.

For failures before materialization, completion is null and constraintsEvaluated false.
No stage infers completion from successful parsing or constraints. API request ID names
are the concrete Step 2 contract; older proposal examples using catalogRevision as an
input field are not the implemented request schema. Clients send catalogId instead.

## Server configuration and boundaries

Default registry: data/ide/backend.json located relative to the source checkout, not
the shell's current directory. A deployed installation must set HARDWARE_DSL_IDE_CONFIG
to its explicit registry path if checkout data is absent. Relative resource paths are
resolved from that configuration file. Only the server owner can change these paths,
MongoDB settings or profile definitions; requests cannot supply them.

The whole request, including semantic stages, shares one admission gate with parsing.
There are no concurrent validations in one server process. Parsing remains bounded;
catalog loading, semantic evaluation and serialization do not have a whole-request
hard resource guarantee. No public multi-user deployment or browser CORS support is
claimed. No database writes, automatic fallback, new dependencies or frontend.

Ctrl+C stops terminal A. The automated verification server was already stopped.
Review Step 2 before further IDE work or a separate IDE commit.
