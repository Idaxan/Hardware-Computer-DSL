# IDE Step 11 — guided compatibility rules

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

## What is new

The authoring panel includes **Compatibility rules**. You can create reusable
rulesets, add ordered Constraints blocks to your computer, apply a ruleset one or
more times, and add inline requirements. Each requirement has two operands, a
comparison operator and a failure message. Existing configuration alternatives,
catalog bundles and fixed-component forms continue to work.

The forms generate approved `Ruleset`, `require ... else` and `apply` syntax.
They do not evaluate hardware in the browser or change the DSL grammar. Applying
the draft checks syntax; **Validate computer** resolves active references, checks
types/units and evaluates the constraints using the Python engine.

## Start and try the example

Save existing work. Stop the old backend in its terminal with Ctrl+C, then run:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token: at least 32 ASCII characters'
.\.venv311\Scripts\python.exe -m hardware_dsl_ide
```

1. Refresh http://127.0.0.1:8765 and reconnect with your token.
2. Click **Open project**, selecting `ide/examples/rules.hardware-project.json`.
3. Select **real-json**, **real-types**, **Draft**, and **No profile**.
4. Inspect Compatibility rules. The SocketMatch ruleset compares MainCPU.Socket
   to Board.Socket. Constraints block 1 applies it. Block 2 checks RAM_1.Capacity
   against 8 GiB and MainCPU.TDP against 65 W.
5. Click **Apply draft**, select **Basic** in Validation setup, and validate.
   Expect three passing requirements and `profile_missing` completion status.
6. In block 2's first requirement, change **Right value / reference** from `8` to
   `16`, leaving Right type as number and Right unit as GiB.
7. Apply again, reselect Basic and validate. The RAM capacity rule fails and shows
   its failure message. You can edit that message to describe the new 16 GiB limit.
8. Deselect Basic, select **Upgrade**, and validate again: all three requirements pass.
   Upgrade contains two 16 GiB modules, but this particular rule checks RAM_1 only;
   it does not aggregate their capacities.
9. Save project for further editing. Download DSL exports source for the read-only
   viewer/engine. The project contains rule definitions but not active checkbox choices.

The TDP comparison is a declared thermal-design limit, not a full power-supply
budget or peak-power check. These three rules do not establish BIOS/QVL support,
physical fit, cooling sufficiency, connector availability or complete-build validity.
The supplied computer is a partial configuration demonstration.

## Create a rule

For a rule local to this computer, click **Add Constraints block**, then
**Add inline requirement** inside that block. Fill these fields:

| Field | Example | Meaning |
|---|---|---|
| Left type | reference | Read an active instance property |
| Left value / reference | MainCPU.Socket | Instance name followed by property path |
| Comparison operator | == | Compare equal values |
| Right type | reference | Compare another instance property |
| Right value / reference | Board.Socket | Motherboard socket |
| Failure message | CPU socket mismatch | Shown when a well-typed comparison evaluates false |

Each reference must have at least two dot-separated identifiers. Nested paths such
as MainCPU.Specifications.Socket are accepted. Use active instance names: a bundle
prefix RAM with Quantity 2 creates RAM_1 and RAM_2, not a single RAM instance.
Renaming a component or prefix does not automatically rewrite references. Validation
reports unresolved references; update the rule deliberately.

Operand types are reference, string, number, boolean and null. Enter string values
without DSL quotes; the emitter quotes and escapes them. Numbers preserve exact
decimal digits and may have a unit such as W, mm or GiB. Boolean text must be true
or false. Null clears/disables its value field. Only number operands enable units.

Supported operators: `==`, `!=`, `<`, `<=`, `>`, `>=`, `contains`, `in`.
For membership, use a referenced array property, e.g. RAM_1.Standards contains
the string DDR5. Operand types and dimensions must make sense; choosing an operator
does not bypass type validation. Unit mismatch or missing-reference errors are
diagnostics, not the rule's declared failure message.

## Reuse rules

1. Click **Add reusable ruleset**. Give it an identifier such as SocketMatch.
2. Complete its first requirement. **Add ruleset requirement** adds more checks.
3. Add a Constraints block (or use an existing block), click **Apply ruleset**,
   and enter the exact ruleset name in **Applied ruleset name**.
4. Apply the draft, choose active configuration options, and validate.

A ruleset definition alone is not automatically applied. An unused definition must
still be structurally valid. Rulesets have no parameters: references use names in
the selected computer. Deleting/renaming a ruleset does not rewrite its applications;
the engine reports an unknown name until you update the applications.

You can apply a ruleset repeatedly, including in different Constraints blocks.
Each application produces separate requirement occurrences. Blocks and entries keep
their order; **Move up**, **Move down**, and **Remove entry** operate within the
surrounding section. At a block's heading, Remove entry removes that entire block.
At a requirement/application, it removes only that entry. Empty blocks are preserved.

## Save behavior and limits

- Fields update the draft immediately. Finish new requirements before Apply or Save;
  incomplete references/operators are rejected without replacing the current project.
- Rule edits invalidate previous results and block DSL download until successful Apply.
  Controls are disabled during requests or pending fixed-component edits; save/discard
  the component form first. Incomplete drafts cannot be saved, so finish before closing.
- Projects with rules use version 3 and include components, groups, and `rules`
  (rulesets plus ordered blocks). Version 1/2 projects remain supported. Removing all
  rule definitions and blocks saves version 2 if groups remain, otherwise version 1.
  Explicit empty blocks count as data and retain version 3. Old editors reject version 3.
- No catalog/profile selection, active option choices, results, tokens or credentials
  are persisted. Choose resources and options again after reopening or applying.
- Limits remain 1 MiB per project and 128 KiB generated source. Strings retain LF
  newlines; CR/unpaired surrogates and unknown nested fields are rejected.
- This first guided form covers one comparison per requirement. Arithmetic, literal
  arrays, nested expression trees and Boolean-only standalone requirements remain
  source-only where supported by the grammar. No arbitrary raw-expression field or
  JavaScript evaluation was introduced. Imported DSL remains read-only, not converted
  or silently reduced to the guided subset. External ruleset import is not included.

## Implementation

Added rules.js (strict editor rule schema and canonical emission), rules-ui.js
(forms, ordering and control guards), the rules project example and focused tests.
Updated author/project emission and version handling, control/render dispatch,
HTML/styles, explicit static routes, static tests and documentation/status records.

The Python parser, AST, domain engine and repository contracts are unchanged. No
new dependencies, database writes, commits or freeze. See [verification](IDE_STEP_11_VERIFICATION.md).
Stop before Step 12 catalog management until the owner authorizes it.
