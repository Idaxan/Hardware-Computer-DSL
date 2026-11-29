# IDE Step 15 — catalog drag and drop

**IMPLEMENTATION AUTHORIZED — 2026-11-21.**

The owner's “continue” authorizes the next proposed milestone. Earlier browser and
live-Mongo acceptance limitations remain open; this does not freeze Step 14.

Select a catalog result to load its snapshot-bound product details, then drag an
explicit selected-product handle to Fixed components or an expanded configuration
option. Selection before dragging avoids asynchronous detail requests during a
native drag. Keep Add buttons as keyboard/touch alternatives.

Fixed-component drops use the existing instance-name field and the exact Add
conversion/generation path. Bundle drops use the existing quantity=1 and empty
prefix defaults. Do not silently auto-name or invent component specifications.

Only accept a drag started by this page. Retain an in-memory model/catalog/snapshot
identity and recheck it on drop, along with busy/author/pending-component guards.
Ignore external text/files, stale selections, removed options and repeated drops.
Changing catalog, searching, selecting a different product or disconnecting cancels
the usable drag. No catalog writes or API changes.

Necessary tests: real handler tests with DOM/DataTransfer doubles for equivalent
button/drop results, bundle quantity defaults, rejected foreign/stale/blocked drops,
and focused existing picker/configuration/project/navigation checks. Do not claim
native browser drag or touch behavior verified by these doubles. Stop before Step 16.

## Owner correction — direct product drag and bounded layout

Supersedes the initial selected-handle design. Drag directly from a product row,
without requiring selection. The snapshot-bound search result already supplies
ID and category required for ModelRef insertion. Keep the same stale/guard checks.
Remove the separate handle. Cap desktop Builder height and scroll panels/list
internally; preserve accessible stacked scrolling below 1000px. Test native mouse
input and geometry in an isolated headless browser with a catalog API fixture.
