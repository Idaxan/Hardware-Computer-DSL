# IDE Step 4 — use the visual workspace

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-18.**

Hardware Studio is now a local browser interface to the existing Python DSL engine.
Load a source file, inspect declarations, select configuration options and validate.
Source stays read-only. Step 5 editing and source generation have not begun.

## What changed from Step 3

Step 3 exposed catalog data through the backend API. Step 4 adds a browser homepage
that uses those APIs and the existing parsing/validation endpoints:

| Before | With Step 4 |
|---|---|
| Terminal/API requests to inspect a document | Load starter or open a local .dsl file |
| AST returned as JSON | Component, configuration and ruleset cards |
| Source positions returned as numbers | Click a card or diagnostic to select its source |
| Validation request assembled manually | Choose profiles/options and click Validate computer |
| Product detail returned as JSON by API | Read catalog product from the component inspector |

The browser sends source and settings as JSON to the local Python backend. Python
remains responsible for parsing, resolution, types, configuration and constraints.
Changing a selection does not rewrite your DSL file. Saving or visually authoring
models is outside this step.

On 2026-11-19 the owner explicitly authorized continuing Step 4. The implementation
was already present, so the follow-up reconciled the stale AGENTS.md stop instruction,
documented this comparison and rechecked the frontend boundary. No production-code
change was needed. This authorization is not recorded as a separate freeze or as
permission to begin Step 5.

## Start it

1. If the old backend is running, stop it with Ctrl+C in its terminal. Restarting
   loads the new routes. During verification port 8765 was occupied; that existing
   process was left alone. Do not start two servers on the same port.
2. Open PowerShell and run:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Choose a private token of at least 32 ASCII characters'
# Optional, only if you want to use the existing Mongo catalog:
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://localhost:27017'
.venv311/Scripts/python.exe -m hardware_dsl_ide
```

3. Keep that terminal open. Visit <http://127.0.0.1:8765> in your browser.
4. Paste the same token into Local session token and click Connect. The token is
   held in tab memory, not browser storage. Refreshing or Disconnect clears it.
5. Click Load starter. Choose starter-json for a demonstration without MongoDB.
6. Nine component cards and one Constraints card appear. Click MainCPU to inspect
   its ModelRef and select its declaration in the read-only source. Read catalog
   product retrieves its specifications from the selected repository.
7. Click Validate computer in Draft mode. Expect eight passing requirements;
   Completion: profile_missing means completeness was not established.
8. Select Complete and illustrative-desktop, then Validate computer again.
   Expect passed with Completion: satisfied for this illustrative profile.
9. To try options, Open .dsl and select `ide/examples/visual_options.dsl`. Use Draft,
   No profile, starter-json, starter-types. Check SampleCPU and validate. Expect one
   passing rule. This fixture deliberately uses the legal group name __proto__ to
   exercise safe selection-key handling. Unchecking it invalidates prior results;
   validating without it reports the group's selection-count requirement.
10. Open `ide/examples/invalid.dsl` to see a deliberate syntax error. Its diagnostic
    selects the error location; the old component diagram is cleared.

Open .dsl reads only the file you choose and sends its source to your local backend.
Edit files in your text editor and reopen them here; this UI does not save changes.
To stop the service, press Ctrl+C in its terminal. No npm command or UI build is needed.

## How it works

The server serves three fixed public UI files from `ide/frontend/`. JavaScript calls
the protected APIs using X-DSL-Token: capabilities for allowed settings, parse for
the AST, validate for engine results, and catalog detail for a selected ModelRef.
An authenticated fixed example route supplies the starter. It cannot read arbitrary
server paths. No catalog writes or Mongo lookups occur during parsing.

Cards project existing AST declarations; they do not introduce hardware wiring or
new grammar. Configuration options, bundles, constraints and rulesets retain their
source-backed inspector. Runtime option selections are sent separately from source.
Materialized instances are shown separately from declarations after validation.

Source spans use Python character offsets, converted to JavaScript UTF-16 indexes
for selection. All user content is rendered as text. UI requests are serialized,
controls disabled during work, document versions checked, and previous validation
invalidated when input/settings change. Authentication and body/resource limits remain
server-side. Only the two default localhost origins on port 8765 are permitted.
The static shell has CSP, nosniff and no-store headers; APIs still require the token.

## Files and limits

- `ide/frontend/index.html`, `style.css`, `app.js`: buildless browser interface.
- `src/hardware_dsl_ide/app.py`: fixed assets/example route and local origin support.
- `tests/ide/test_frontend.py`: seven HTTP boundary and static-serving cases.
- `ide/examples/`: two manual walkthrough fixtures; invalid.dsl is intentionally invalid.
- `ide/workspace-preview.jpg`: browser verification screenshot.
- Step 4 design/verification, Step 3 approval, README and documentation index: current status.

This step uses vanilla browser APIs to avoid new dependencies for a small read-only
view. React/TypeScript and a diagram library remain options for approved authoring
work. The UI currently runs from this source checkout, not a standalone frontend
wheel. It does not provide drag/drop, wiring, source editing, undo, saved layouts,
catalog search screens or source regeneration. Catalog detail is available per ModelRef.
It is a projection/validation workspace, not the complete visual-authoring IDE.

Existing Windows bounded parsing, 128 KiB source limit and engine limitations still
apply. No guarantee of whole-pipeline or browser memory limits is added. Passing
checks means only the supplied profile and declared rules passed, not manufacturer
certification. Mongo availability depends on the configured local service and snapshot.

Review package: `ide_step_4_review.zip`. No new dependencies, commit, push or freeze.
Stop before Step 5 until the owner reviews this step and authorizes further work.
