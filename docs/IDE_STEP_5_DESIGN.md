# IDE Step 5 — initial visual authoring

**IMPLEMENTATION AUTHORIZED — owner review pending. 2026-11-19.**

The owner approved Step 4 and authorized Step 5. Implement the roadmap's first
editable subset: one new computer (Desktop/Laptop/Server), ordered fixed catalog
or inline components, and scalar properties (string, exact number with optional
unit, boolean, null). Add/edit/remove components and properties through forms.
Categories remain free identifiers, not a fixed hardware keyword list.

Use an explicit new-document authoring mode; imported source remains read-only.
Never deserialize an arbitrary imported AST into a partial editable model or silently
drop rules/configurations/comments. Existing viewing and validation stay available.
No AST, grammar or engine changes. No dependencies or public hosting.

Canonical emitter in a separately testable browser module validates identifier
shape/reserved words, numeric spelling and exact string escaping. Numbers remain
strings until the Python parser reads them. Property order is retained. A draft
is separate from the generated/parsed source; dirty forms disable validation and
download until Apply updates the source and parsing succeeds. Parser success is
not semantic success. Empty computers are permitted syntax and may fail completion.

Draft edits invalidate old results immediately. Download only the current successfully
parsed generated source, as a new .dsl file through the browser. No server file writes
or overwrite of imported files. Keep an in-memory draft when switching to an imported
viewer; returning to Author restores it. Refresh/close loses drafts, with a native
unsaved-change warning. No claim of full project persistence or layout round-trip.

Use existing buildless UI and authenticated parse/validate endpoints. Keep resource
limits, single-operation guard, version checks and source-backed unsupported cards.
New fixed JS resource route; capability advertises the scoped authoring subset.

Necessary checks: deterministic emission, escaping, exact numbers, units, rejected
identifiers/injection, duplicate names, Python parsing of emitted examples, existing
IDE API regression, and browser create/edit/download workflow. Preserve protected
hashes and Phase 4 source/tests. Stop before Step 6; no commit or freeze.

Deferred: editing imported source, arrays/objects forms, configuration/bundle/rule
authoring, drag/drop and layout files, undo history, catalog search palette, and
durable editable-project storage. Downloaded DSL reopens in read-only mode.
