# IDE Step 10 — configuration alternatives and bundles

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

## What changed

The authoring panel now has **Configuration alternatives**. You can add/remove
groups, edit their names and minimum/maximum selections, add/copy/remove named
options, and assemble each option from catalog products. Each bundle entry has an
exact integer quantity and optional instance prefix. Existing fixed components
remain outside the groups and are always included.

The engine, grammar and AST are unchanged. The new editor emits the already-approved
Config/Components/Quantity syntax. Selecting an option activates its entire bundle.
Limits count options, not the number of products or instances inside them.

## Restart and try the supplied project

1. Save current work. Stop your existing backend with Ctrl+C in its terminal.
2. Start the updated backend:

   ```powershell
   cd C:\Users\IAN\Documents\ComputerHardwareDSL
   $env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token: at least 32 ASCII characters'
   .\.venv311\Scripts\python.exe -m hardware_dsl_ide
   ```

3. Refresh http://127.0.0.1:8765 and connect with your token.
4. Click **Open project** and choose
   `ide/examples/configurable.hardware-project.json`.
5. Select **real-json**, **real-types**, **Draft**, and **No profile** in Validation setup.
6. Inspect the group named MemoryChoice. Its minimum and maximum are both 1.
   Basic contains one 8 GiB Kingston module. Upgrade contains two 16 GiB Kingston
   modules and one Samsung 990 PRO 1 TB SSD. CPU and motherboard are fixed.
7. Click **Apply draft**. Under Validation setup, select **Basic**, then
   **Validate computer**. Expect three materialized instances: CPU, board, RAM_1.
8. Deselect Basic and select **Upgrade**. Validate again: expect MainCPU, Board,
   RAM_1, RAM_2 and Disk_1. Expanding **Materialized instances** shows these names.
9. Select neither or both alternatives and validate: the engine reports a selection
   error because this group requires exactly one option.
10. **Save project** preserves editable definitions. **Download DSL** exports source.

This example demonstrates selection/materialization, not a complete computer or a
compatibility-certified build. It contains no compatibility rules. A passing Draft
result still reports profile_missing. Mongo also works by selecting real-mongo with
the URI environment variable configured as documented in Step 9.

## Build your own alternatives

1. Click **Author a computer**. Complete or discard any pending fixed-component form.
2. In Configuration alternatives, click **Add configuration group**. Give it an
   identifier such as StorageChoice. The initial option is empty until you add a product.
3. Set minimum/maximum selected options. Use 1/1 for exactly one alternative,
   0/1 for an optional alternative, or a maximum greater than 1 for multiple choices.
   The maximum must not exceed the number of options. Each group needs an option.
4. Name the option, for example FastStorage.
5. In **Browse catalog products**, Load catalog, search and select a product.
   Back in the desired option, click **Add selected catalog product to option**.
   This appends a bundle entry. The picker's **Add selected product** button still
   creates a fixed component instead; choose the button matching your intent.
6. Alternatively click **Add bundle entry** and enter the exact catalog ModelRef ID.
   Complete every blank entry or remove it before Apply/Save.
7. Set Quantity to a positive whole number. Use an optional prefix, e.g. Disk:
   quantity 2 creates Disk_1 and Disk_2. Even quantity 1 with that prefix produces
   Disk_1. Leave the prefix blank for engine-generated group/option/entry names.
8. Add another product to the same option to make a multi-product bundle. Use
   **Add option** for an empty alternative, or **Add option copy** to duplicate the
   current option with a new name and independently editable entries.
9. Apply draft, choose active options in Validation setup, and validate. Save project.

Fields update the draft immediately; there is no separate Save option button.
Adding, editing or removing configuration data invalidates previous results and
blocks DSL download until Apply succeeds. Incomplete drafts cannot be saved or
applied. Finish entries before closing; the unsaved-work warning remains active.
Configuration controls are disabled during requests and while a fixed-component
form has pending edits. Save/discard that form to continue. Changing the selected
catalog disables stale picker additions until a product is loaded from that catalog.

All definitions, including unselected options, must be valid. Active naming collisions
are reported by the engine; alternative options may reuse prefixes when not selected
together. The editor does not guess compatible products or change a product's category.

## Saved project contract

- Version 1 remains supported and preserves the existing fixed-component format.
- Version 2 adds `groups` to the draft. Each group has name, minSelections,
  maxSelections and options. Each option has name and components. Each entry has
  modelRef, quantity and instancePrefix. Numeric editor values are exact strings.
- Documents containing groups save as version 2. Removing all groups saves version 1.
  Old IDE versions cannot open version 2; keep the updated editor to edit these files.
- Unknown fields/versions and malformed nested values are rejected before replacing
  the existing draft. Duplicate group/option names and invalid identifiers are rejected.
- Projects save definitions, not current checkbox selections, catalog/profile choice,
  results or tokens. After reopening or reapplying, choose resources and options again.
- The project limit remains 1 MiB and generated DSL 128 KiB. Configuration integer
  fields use canonical unsigned digits (no leading zeros) and at most 128 digits;
  that is an editor limit, not a frozen language rule. Engine instance limits remain
  authoritative; large quantities are not a promise of unlimited materialization.

## Files and boundaries

Added config.js (strict group schema and source emission), config-ui.js (forms and
picker integration), the configurable project example, focused tests and documentation.
Updated author.js, project.js, author-ui.js, app.js control dispatch, HTML/CSS,
explicit backend asset routes, static tests and status/index documents.

This increment edits catalog-backed option bundles. Inline option Specifications,
PriceDelta, explicit Instance naming, rules editing and arbitrary recursive values
remain outside the forms. They remain supported by the DSL where already implemented.
Imported `.dsl` files stay in the source-backed read-only viewer: they are not
converted to this editable subset or silently rewritten. Fixed inline authoring remains.

No new dependencies, database writes, grammar/AST changes, commits or freeze.
See [verification](IDE_STEP_10_VERIFICATION.md). Stop before Step 11 rules authoring.
