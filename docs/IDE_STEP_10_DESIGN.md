# IDE Step 10 — configuration and bundle authoring

**IMPLEMENTATION AUTHORIZED. 2026-11-20.**

Add editable Config groups, named options, selection bounds and catalog component
bundles to the existing authoring panel. Each bundle entry has ModelRef, positive
integer Quantity and an optional InstancePrefix. Use the existing picker to append
the selected product to an option. Category is resolved from the catalog; no new
hardware keywords or language semantics. The current fixed-component editor remains.

Emit existing Components object-array syntax even for a one-component option.
Keep engine materialization and selection validation authoritative. Runtime choices
use the existing Validation setup controls after Apply; project files save option
definitions, not validation selections or results. New forms update the draft
immediately, including incomplete values; Apply/Save reject incomplete drafts.

Project version 1 remains supported unchanged. Version 2 adds exactly `groups` to
the draft. Save version 2 only when groups exist; old fixed-only projects retain
version 1. Strictly validate nested shapes, exact integer strings and Unicode.
No conversion of imported DSL to editable forms. No rules editing, inline option
specifications, PriceDelta or arbitrary recursive-value editor in this increment.

Acceptance: generate/parse groups and bundles; materialize different selections and
quantities through the existing API; reject selection-bound violations and active
name collisions; preserve version-2 project data and version-1 compatibility;
protect pending fixed-component edits and source-export guards. Focused new cases
plus one IDE regression run, no new dependencies. Stop before Step 11.
