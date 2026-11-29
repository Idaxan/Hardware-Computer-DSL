# IDE Step 7 — save and reopen editable projects

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

Step 7 adds portable project files. Unlike a DSL export, a project reopens with
editable computer and component forms. No language or engine contracts changed.

## Usage

Save any existing work before refreshing. Restart your normal backend to load the
new project.js route, then open http://127.0.0.1:8765 and reconnect:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token: at least 32 ASCII characters'
.venv311/Scripts/python.exe -m hardware_dsl_ide
```

If port 8765 is occupied, stop the old backend in its terminal with Ctrl+C first.

1. Click **Author a computer** and create or edit components as before.
2. Click **Add component** or **Save component** to commit any pending component form.
   Project saving is disabled while that form has unsaved changes. Alternatively use
   **Discard component form** to abandon those pending changes.
3. Click **Save project**. Keep the downloaded `computer.hardware-project.json`.
   Current computer name/type are included even if Apply has not been clicked.
4. You can now close or refresh the browser. Later, reconnect and click **Open project**.
5. Choose the saved JSON file. The editable forms return. If replacing unsaved work,
   confirm replacement or cancel to keep the current draft.
6. Click **Apply draft** to generate and parse source, then choose the desired catalog
   and profiles and **Validate computer**. Previous validation results are never restored.
7. Save project again after further edits. The browser controls filenames and downloads;
   the IDE does not overwrite the previous file automatically.

| Action | File and purpose |
|---|---|
| Save project / Open project | Versioned JSON; resume editing the supported authoring subset |
| Download DSL / Open .dsl | DSL source; run in the engine or view read-only in the IDE |

Keep the project JSON as well as any DSL export. Downloading DSL alone does not
clear the unsaved-project warning. A download request is not confirmation that the
browser/user ultimately kept the file; check your Downloads folder before closing.

## Implementation

`ide/frontend/project.js` validates and serializes format `hardware-dsl-project`,
version 1, with exactly one draft. It preserves ordered components/properties,
exact number strings, units and multiline strings. String fields use textareas so
reopening multiline values does not silently strip line breaks. Input controls are
disabled during requests. The file contains no tokens, validation results, credentials,
server paths, profile choices or layout metadata.

Files are limited to 1 MiB; generated source remains limited to 128 KiB. Unknown
versions, unknown fields, malformed nested values and unsupported scalar shapes are
rejected before replacing any current state. CR characters in string values are
rejected; LF multiline values round-trip. Standard JSON.parse semantics apply to
JSON object keys; this format is intended for the IDE's own generated project files.

Project reads and downloads happen locally in the browser. Applying a restored
draft uses the existing authenticated parser API; validation remains in Python.
No server file-write endpoint, Mongo writes, dependencies or cloud storage were added.

Changed: project.js, author-ui.js, index.html, app.js control disabling, style.css,
the IDE static route, project tests and static tests. Added Step 6 approval and Step 7
design/implementation/verification; updated current status documents and review ZIP.

## Limits

This is explicit file saving, not autosave, undo history or a durable browser database.
Only the existing authoring subset is editable: one computer with fixed components
and scalar properties. Imported DSL, rules, configurations, bundles and arrays/objects
are not converted into partial projects. Catalog/profile settings must be chosen again.
Saving validates project shape and source generation, not hardware compatibility.

Step 7 awaits review. No freeze, commit or push. Stop before Step 8.
