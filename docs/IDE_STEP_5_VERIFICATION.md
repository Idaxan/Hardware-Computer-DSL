# IDE Step 5 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-19.**

Final focused suite on Python 3.11.9/Windows: `pytest tests/ide -q` returned
**88 passed, one existing Starlette/HTTPX warning in 9.46 seconds**. This includes
25 new emitter/parser cases and 63 existing IDE cases, with static serving coverage
extended for the two new scripts. No new dependency installation or full engine rerun.
Node is used only to execute the actual JavaScript emitter in those tests; tests
explicitly skip if Node is unavailable. All 25 executed here. JavaScript syntax
checks passed for author.js, author-ui.js and app.js.

Coverage: all computer types, dynamic category names, all 14 reserved identifiers,
exact large integers and signed decimal lexemes, numeric units, boolean/null,
quotes/backslashes/control escapes/non-BMP Unicode, duplicate properties/components,
malformed numbers and injection attempts, unpaired surrogates, 128 KiB emission limit,
and unresolved ModelRef string preservation. Generated output is parsed by the frozen
production parser; semantic meaning remains the existing validation pipeline's job.

The first run had three Unicode comparison failures caused by Windows' default
subprocess decoding in the new test harness. Explicit UTF-8 fixed the harness;
25 targeted cases and then all 88 IDE cases passed. The emitter/parser needed no
Unicode behavior change.

Browser checks on a temporary loopback server at port 8766 verified:

- Create a computer and catalog CPU, apply, display the generated card and draft-validate.
- Rename the component, save and reapply; dirty forms disable validation and download.
- Download authored.dsl; read the actual downloaded UTF-8 file and parse it with Python.
  The copied review fixture is ide/examples/authored_cpu.dsl.
- Reopen the downloaded file through the file chooser: authoring panel hidden and
  export disabled, preserving the separate read-only imported-document mode.
- Return to the retained draft, remove the component, apply an empty computer, then
  add the CPU again. Edit loads its prior property values into the form.
- Visual layout inspected; screenshot saved as ide/authoring-preview.jpg.

A download attempt in the visible tab timed out while the draft had changed. That
tab was left untouched and retained for the user; isolated-tab export succeeded.
The temporary 8766 server remains available for that active preview handoff. Its
extra origin exists only in process memory, not production configuration. The usual
module runner still binds 8765. No existing user process was stopped.

Browser smoke checks are tool-driven, not automated regression tests. Mobile/accessibility,
all scalar form combinations, unload-warning behavior and long-session resource use
are not comprehensively browser-tested. There is no durable draft/project storage,
imported-source editing, array/object/configuration/rule authoring or full round-trip
guarantee. Download success does not establish semantic completeness.

All 12 protected SHA-256 hashes matched; all 80 Phase 4 source/test files matched
phase4_checkpoint.zip byte-for-byte. Historical prototype and frozen specs unchanged.
No Mongo writes, dependency changes, commit, push or freeze. Stop before Step 6.
