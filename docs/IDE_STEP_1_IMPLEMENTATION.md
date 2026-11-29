# IDE Step 1 — running the local backend

**COMPLETE AND APPROVED. See IDE_STEP_1_APPROVAL_RECORD.md.**

This is the historical Step 1 scope. Step 2 adds the validation route and updates
capabilities; use IDE_STEP_2_IMPLEMENTATION.md for current validation instructions.

Phase 4 was saved in local Git commit `65a3c85` (Complete Phase 4 DSL engine, CLI and
documentation). Nothing was pushed. `phase4_checkpoint.zip` is a separate verified
local backup. The new IDE changes are intentionally uncommitted pending review.

## Where it lives

The existing `src/hardware_dsl/` engine is unchanged. New `src/hardware_dsl_ide/`
contains app.py (HTTP adapter), models.py (request/projection types), __main__.py
(loopback runner), and __init__.py. Tests are in tests/ide. Dependencies are recorded
in requirements-ide.txt and optional ide/ide-test package extras. They were installed
only in the project Python 3.11 environment. A future frontend can live in ide/frontend;
that directory and the frontend have not been created.

The DSL itself is a Python library, not a server. **Uvicorn runs the server; FastAPI
receives HTTP/JSON and calls the existing library.** No source is executed as Python.

```mermaid
sequenceDiagram
    participant Client as Test client / future IDE
    participant API as Local FastAPI service
    participant Parser as Bounded DSL parser
    Client->>API: POST JSON (documentId, documentVersion, source)
    API->>Parser: parse_program_bounded(source, source_id=documentId)
    Parser-->>API: AST or structured syntax failure
    API-->>Client: JSON AST/diagnostics + document version
```

## Start and stop

From the project root, in PowerShell terminal A:

```powershell
# Enter a private local token of at least 32 ASCII characters.
# Use the same token in terminal B. Do not save it in source or Git.
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Local session token' -MaskInput
.venv311/Scripts/python.exe -m hardware_dsl_ide
```

The server waits at http://127.0.0.1:8765 until Ctrl+C. No browser is launched.
Health is available at http://127.0.0.1:8765/health. There is no frontend homepage yet.
In terminal B:

```powershell
$token = Read-Host 'Same local session token' -MaskInput
$headers = @{ 'X-DSL-Token' = $token }
Invoke-RestMethod http://127.0.0.1:8765/api/v1/capabilities -Headers $headers
$body = @{
    documentId = 'starter.dsl'
    documentVersion = 1
    source = Get-Content data/starter/desktop.dsl -Raw -Encoding utf8
} | ConvertTo-Json
$result = Invoke-RestMethod http://127.0.0.1:8765/api/v1/parse -Method Post -Headers $headers -ContentType 'application/json; charset=utf-8' -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
$result.status
```

Expected status: parsed. Inspect `$result.ast` or `$result.diagnostics` for details.
This only establishes syntax, **not hardware validity**. On finishing, Ctrl+C in
terminal A and remove its token with `Remove-Item Env:HARDWARE_DSL_IDE_TOKEN`.
Read-Host -MaskInput requires modern PowerShell; supply the environment variable using
your normal private environment setup if that option is unavailable.

Fresh environment installation, only after required approvals:
`python -m pip install -r requirements-ide.txt`, then install the existing project
editable with its development dependencies. The current editable .venv311 already
discovers the new sibling package; no new interpreter is needed.

## Exact Step 1 scope

GET /health returns liveness; GET /api/v1/capabilities advertises limits and unavailable
features; POST /api/v1/parse accepts only documentId/documentVersion/source. Authenticated
OpenAPI schema is available at /openapi.json; interactive documentation pages are disabled.
Input has no file-path, database-URI or catalog-write field. No `/validate` endpoint
exists yet, although the engine/CLI already have full validation capabilities.

API v1 responses echo the document identity/version. Valid syntax returns status parsed,
AST projection and diagnostics []; bad syntax returns status invalid, ast null and
source diagnostics, both HTTP 200. Operational/request errors use non-200 statuses
described in IDE_STEP_1_DESIGN.md. Error bodies omit source/token/server exception details.
The frontend must discard responses for outdated document versions.

The AST projection tags Decimal as {"decimal":"..."} and integers outside JavaScript's
safe range as {"integer":"..."}. This differs intentionally from the CLI's inspection
format for large integers. Node types/spans retain original syntax meaning; no JSON
AST input or graph serialization is implemented.

## Limits and next decision

The runner binds loopback only, one process, one active parse. Browser Origin headers
are rejected until a specific frontend integration is approved; no broad CORS policy.
HTTP body limit is 1 MiB, decoded source 128 KiB. The existing worker enforces its other
approved limits. HTTP decoding/output occur in-process; no whole-service hard memory
guarantee or immediate cancellation-on-disconnect is claimed. Parsing is unavailable
on non-Windows hosts in this step; there is no unbounded fallback.

Review Step 1 before proceeding. Recommended Step 2: versioned validation endpoint
with configured catalog/type/profile choices, using the existing semantic pipeline.
Catalog browsing and visual frontend follow separately. No new step or freeze is
implied by this implementation.

Implementation references: [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/),
[Pydantic strict mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/),
[Starlette middleware](https://starlette.dev/middleware/).
