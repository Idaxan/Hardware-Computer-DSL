# IDE Step 11 — guided rules authoring

**IMPLEMENTATION AUTHORIZED. 2026-11-20.**

Add guided comparisons with reference or scalar operands, the approved comparison
operators, and an else message. Add named reusable rulesets and ordered Constraints
blocks containing require or apply entries. Preserve multiple blocks and repeated
applications. The Python pipeline remains authoritative for reference resolution,
types/units and evaluation; do not execute expressions in JavaScript.

The initial form supports dotted references, string/number/Boolean/null literals,
quantity units, equality/order and contains/in. Array membership uses referenced
array properties. Arithmetic and literal-array expression editing remain source-only;
do not accept unchecked raw DSL expressions or silently rewrite imported source.

Project version 3 adds `rules` (rulesets and blocks) alongside groups and components.
Versions 1/2 retain their contracts; save the earliest version that represents the
draft without losing data. Ordered blocks and entries round-trip exactly. Fields
update the draft immediately; incomplete forms prevent Apply/Save. Pending fixed
component edits disable rule actions. Renaming hardware does not guess reference
rewrites: Python validation reports stale references.

Verify pass/fail/type-error outcomes, reusable/repeated applies, multiple blocks,
escaping/injection rejection, v1/v2 compatibility, v3 persistence, configuration
integration and UI edit guards. Use existing tools/dependencies, no engine/grammar
changes or database writes. Document limitations and stop before Step 12.
