# IDE Step 3 — catalog browsing and how to try it

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-18.**

You can run and try the backend now. There is still no visual editor homepage;
the read-only visual interface is Step 4. Step 3 provides the catalog data that it
will display. Earlier parsing and validation endpoints remain available.

## Delivered

Authenticated read-only endpoints list categories, search/page product summaries,
retrieve one product's specifications, and describe registered properties/units.
Both configured JSON and Mongo snapshots work. No dependencies, catalog writes,
grammar changes or engine repository-interface changes were needed.

| GET endpoint | Purpose |
|---|---|
| /api/v1/catalogs/starter-json/categories | Category descriptions and product counts |
| /api/v1/catalogs/starter-json/models | Searchable, paginated product summaries |
| /api/v1/catalogs/starter-json/model?modelId=sample-cpu-a6 | One product with raw specifications |
| /api/v1/type-profiles/starter-types?category=CPU | Property types, dimensions, flags and units |

Replace starter-json with starter-mongo to read the configured MongoDB revision.
Only server-configured catalog/profile IDs are accepted; there are no client-supplied
paths or connection strings. Capabilities now reports catalog true, validate true on
Windows, and visualEditing false. Registered resources are not a health guarantee
that every backend is currently reachable.

## Start the backend: terminal A

Open PowerShell in the project root. Stop an older server with Ctrl+C first so the
new process loads the new routes.

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token, at least 32 ASCII characters'
# Optional, only needed for starter-mongo:
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://localhost:27017'
.venv311/Scripts/python.exe -m hardware_dsl_ide
```

Leave this terminal running. There is no need to reinstall packages. The server binds
127.0.0.1:8765; no browser launches. Opening / in a browser is not a visual IDE.

## Try browsing: terminal B

Open another PowerShell terminal:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$token = Read-Host 'Same token as terminal A'
$headers = @{ 'X-DSL-Token' = $token }
$base = 'http://127.0.0.1:8765/api/v1'

# 1. List the categories. Expect nine categories, three products each.
$categories = Invoke-RestMethod "$base/catalogs/starter-json/categories" -Headers $headers
$categories.categories | Format-Table name,modelCount,description

# 2. List the three CPU products.
$cpus = Invoke-RestMethod "$base/catalogs/starter-json/models?category=CPU" -Headers $headers
$cpus.models | Format-Table id,name,category

# 3. Search by text in product ID, name or manufacturer.
$matches = Invoke-RestMethod "$base/catalogs/starter-json/models?q=a6" -Headers $headers
$matches.models | Format-Table id,name

# 4. Read one product's specifications.
$detail = Invoke-RestMethod "$base/catalogs/starter-json/model?modelId=sample-cpu-a6" -Headers $headers
$detail.model.specifications | ConvertTo-Json -Depth 20

# 5. Read the property definitions needed to build a CPU editor form.
$profile = Invoke-RestMethod "$base/type-profiles/starter-types?category=CPU" -Headers $headers
$profile.categories.CPU | ConvertTo-Json -Depth 20
$profile.units | ConvertTo-Json -Depth 10
```

For arbitrary search terms or product IDs, encode the value with
`[uri]::EscapeDataString($value)` before inserting it into a URL. The detail endpoint
uses a query parameter so IDs containing slashes are not interpreted as path segments.

Test pagination:

```powershell
$page1 = Invoke-RestMethod "$base/catalogs/starter-json/models?limit=10" -Headers $headers
$page1.total                 # 27 matching products overall
$page1.nextOffset            # 10
$page1.models | Format-Table id,name
$page2 = Invoke-RestMethod "$base/catalogs/starter-json/models?limit=10&offset=10&snapshot=$($page1.snapshot)" -Headers $headers
$page2.models | Format-Table id,name
```

Test MongoDB (the URI must have been set in terminal A before server startup):

```powershell
$mongo = Invoke-RestMethod "$base/catalogs/starter-mongo/models?category=CPU" -Headers $headers
$mongo.models | Format-Table id,name
```

All starter hardware is fictional development data. A product appearing in a catalog
does not establish that it fits the current computer. Use POST /api/v1/validate as
documented in [Step 2](IDE_STEP_2_IMPLEMENTATION.md) to check selected hardware.

Stop the service with Ctrl+C in terminal A. The verification server was already stopped.
Remove the token environment variable when finished; do not save it in project files.

## Search and response rules

Model queries accept category (exact, case-sensitive), q (case-insensitive literal
substring in ID/name/manufacturer), offset (>=0), limit (1..100; default 20), and optional
snapshot (64 lowercase hexadecimal SHA-256 characters). Search is not a regex and
does not search intrinsic property values. Results sort by exact product ID.
total counts all matching records before pagination. nextOffset is null at the end;
offset beyond the result set returns an empty page.

Catalog responses include catalogId, catalogRevision and snapshot. The revision label
is server configured; snapshot fingerprints actual exported/read UTF-8 text. Formatting
and line-ending differences change the digest, even for semantically equal catalogs.
Do not assume JSON and Mongo digests are identical. Supply the returned snapshot for
later pages/details if consistency matters; a changed snapshot returns HTTP 409.
Without that parameter, every request reads the current configured snapshot.

Model detail returns ID, name, category, manufacturer and raw immutable catalog
specifications. Decimal and large integers use the existing lossless IDE tags.
Profile metadata returns nested types, required/infer_unit flags, unit definitions
and canonical unit mappings. It describes the profile, not automatically a category's
presence in a particular catalog. Unit factors are tagged Decimals, not float values.

Unknown catalog/profile/category/product: 404. Bad query: 422. Resource failure: 503,
sanitized. Missing/wrong token: 401. All data-loading routes share the parse/validation
admission gate; busy requests return 429. Product creation/update/deletion is unsupported.
Browser Origin requests remain blocked until the frontend integration is designed.

## Implementation and limits

New browsing.py creates IDE projections. registry.py adds catalog_index and
describe_profile. app.py adds GET routes; no edits to hardware_dsl engine modules.
Since the repository protocol deliberately has no enumeration method, the IDE reads
one configured snapshot, validates it with JsonCatalogRepository, enumerates IDs from
that exact text, then obtains values through public get_model. Mongo text comes from
the existing validated export_catalog API. No private repository state is accessed.

Whole snapshots are loaded and indexed per request; JSON browsing is capped at 8 MiB,
matching the Mongo adapter limit. Paging bounds the number of summaries returned,
not the amount of source catalog loaded. This is suitable for the starter catalog,
not a server-side indexed large-product search service. Detail/profile responses and
semantic stages have no whole-server hard resource guarantee.

See [verification](IDE_STEP_3_VERIFICATION.md). Step 2 is approved; Step 3 awaits your
review. No frontend implementation, separate freeze or IDE commit was performed.
