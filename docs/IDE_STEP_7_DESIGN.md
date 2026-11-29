# IDE Step 7 — portable editable projects

**IMPLEMENTATION AUTHORIZED — awaiting review.**

Add Save project and Open project to the existing local browser IDE. Use a versioned
JSON file named computer.hardware-project.json: format hardware-dsl-project, version 1,
draft containing exactly the Step 5 authoring model. No AST changes or new grammar.
Project files preserve ordered components/properties and exact scalar text/units.
They exclude tokens, source paths, catalog credentials, validation results and UI layout.
Validation setup remains the current session's explicit choices, not saved certification.

Save includes current computer name/type and committed component forms; pending
component edits must be saved or discarded first. It validates structure and emission,
but does not require semantic success or contact MongoDB. This is a download, not an
overwrite or autosave. Keep JSON to resume editing; DSL export remains a separate artifact.

Open caps input at 1 MiB, accepts only the exact versioned schema, checks nested keys,
types, scalar units, identifiers, duplicates and generated 128 KiB source bound.
Unknown versions/fields are rejected rather than silently discarded. Strings must
round-trip through browser form controls; reject CR characters (use LF) to avoid silent
textarea normalization. Use text rendering only. Fully validate before any replacement.
Confirm replacement only when current draft has unsaved work. On success, clear pending
forms, generated source, AST and validation; require Apply draft to parse again.

Project contents are read locally; source is sent only to the existing authenticated
local parser when Apply is clicked. No server filesystem writes or new dependencies.
Preserve the source-only read-only importer. No imported DSL-to-project conversion.

Acceptance: exact project save/open round-trip through generator and parser, malformed/
future/oversized payload rejection, pending-edit protection, actual browser save/open/
edit workflow, focused IDE regression, frozen-file integrity. Document limits and stop
before Step 8. No commit/freeze.
