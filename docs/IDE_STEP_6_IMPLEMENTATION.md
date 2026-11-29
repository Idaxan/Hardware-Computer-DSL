# IDE Step 6 — integration checks and reliability fixes

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-19.**

The roadmap puts integration checking after initial visual authoring. Step 6 verifies
and hardens the Step 5 subset. It does not add new forms for rules, configurations,
bundles or imported-source editing. Step 5 is approved; Step 6 is ready for review.

## What changed

| Change | Effect for the user |
|---|---|
| Unicode/line-ending selection conversion | Clicking a declaration selects the correct source even when an emoji precedes it in a Windows CRLF document |
| Document ID plus version response checks | Results belonging to another document or version are ignored |
| Shared export guard | Download enablement and its click handler use the same checks for pending changes, successful parsing and current source |
| Strict emitter token boundaries | Trailing line endings in identifier, unit or numeric fields are rejected rather than accepted by JavaScript's end-of-line regex behavior |
| End-to-end integration coverage | Generated source is checked through the API, resolver, configuration and declared-constraint pipeline |

`workspace.js` contains small pure functions used directly by the viewer and author
controller. It is served as a fixed static resource alongside existing scripts.
It does not replace Python parsing or semantic validation. No grammar, AST, catalog
repository, engine behavior or database writes changed.

## How to use it

Download any current draft before refreshing. Restart your usual backend so it loads
the new script route, then reload the browser and reconnect:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token: at least 32 ASCII characters'
.venv311/Scripts/python.exe -m hardware_dsl_ide
```

If an older server occupies port 8765, stop it with Ctrl+C in its own terminal first.
Open <http://127.0.0.1:8765>. The authoring steps are unchanged; see
[the Step 5 walkthrough](IDE_STEP_5_IMPLEMENTATION.md).

To see compatibility validation:

1. Connect and open `ide/examples/socket_pair.dsl` using **Open .dsl**.
2. Choose starter-json, starter-types, Draft and No profile. Click Validate computer.
   Expect one passing socket rule and profile_missing completion.
3. In an external text editor, save a separate copy replacing `sample-cpu-a6` with
   `sample-cpu-b8`. Reopen that copy and validate. Expect the socket rule to fail.
4. Select Complete with illustrative-desktop. This two-component example is incomplete;
   completion checking fails. A passing socket rule alone never makes it a full build.

The IDE intentionally does not invent compatibility constraints. A new author draft
with no rules may pass Draft while containing incompatible parts. Add required rules
in an external text editor for now, then load the resulting DSL read-only. The starter
document demonstrates a larger set of explicit constraints.

The UI still holds drafts only in memory. Save downloaded source before closing.
Imported source stays read-only; downloadable authoring remains the Step 5 subset.
No new dependencies or commands are required for users.

## Files and remaining limits

Added workspace.js, tests/ide/test_integration.py, socket_pair.dsl, Step 5 approval,
and Step 6 design/implementation/verification. Updated app.js, author.js, author-ui.js,
index.html, IDE app.py, static-resource tests and current project status documentation.

Five new integration cases complement existing tests instead of duplicating the engine
suite. See [verification](IDE_STEP_6_VERIFICATION.md) for actual runs and limits.
This is not a full browser automation or production deployment certification. Mobile
and accessibility coverage, durable editable projects, broader visual authoring,
saved layouts and non-Windows bounded execution remain unresolved/future work.

Review package: `ide_step_6_review.zip`. No commit, push, freeze or later-step work.
