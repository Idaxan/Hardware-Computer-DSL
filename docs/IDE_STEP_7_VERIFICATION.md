# IDE Step 7 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

The November 19 run passed 104 IDE cases (11 new project cases), with one existing
Starlette/HTTPX deprecation warning in 21.81 seconds. Node executed the actual project
codec and emitter; Python parsed the emitted DSL. No dependencies were installed.

Browser evidence from November 19:

- Created a CPU project and downloaded computer.hardware-project.json.
- Refreshed into a new session, reconnected, reopened that file and restored editable
  name, category and ModelRef fields.
- Renamed the restored component; pending edits disabled Save project.
- Opening an invalid JSON file displayed an error and retained the pending edit.
- Opening a valid file prompted before replacement. Cancel retained the draft, then
  Save component and Apply draft were clicked.

The temporary browser tab expired across the interruption before the last parse/
validation result could be observed. That outcome is not claimed as a browser pass.
The November 20 follow-up adds an automated saved-project -> reopened project ->
generated DSL -> validation API check, asserting the restored instance and honest
profile_missing completion. It uses the production in-process parser for this case;
the existing service tests retain bounded-worker coverage.

Automated cases cover exact save/open/edit/save values, Unicode and multiline strings,
exact numeric spelling, unsupported version/format/keys, credential-like extra fields,
bad types/units/arrays, CR handling, invalid JSON and oversized input. Static asset tests
cover project.js. Browser smoke checks are not a complete DOM automation suite.

Remaining limits: no autosave, layout persistence or full-language editable import;
download completion depends on the browser; no new mobile/accessibility campaign,
live Mongo run or long-session resource benchmark. Review package excludes caches,
environments, Git metadata and credentials. No frozen contracts changed.

Final November 20 run: **105 passed, one existing warning in 27.05 seconds** on
Python 3.11, including all 12 project cases. All 12 protected hashes matched and
all 80 Phase 4 source/test files matched phase4_checkpoint.zip byte-for-byte.
