# IDE Step 15 — catalog drag and drop

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

## How to use

1. Save current work before refreshing the browser to load this frontend update.
   No new backend route or dependency is required for Step 15. If upgrading from
   before the separate-page refinement, restart the backend for that earlier route.
2. In Computer Builder, choose Author a computer or open an editable project.
   Choose Active catalog, Load catalog and search for hardware.
3. For fixed hardware, enter a unique New instance name (for example MainCPU).
   **Drag the product card itself** onto Fixed components. No prior selection or
   separate drag handle is required. Invalid/duplicate instance names are rejected.
4. For a bundle, expand Configuration alternatives, create a group/option and
   drag the product card onto that option. Quantity starts at 1; prefix is empty.
5. Apply & review, choose options/profiles and Validate computer. Save project.

Click a product to inspect its full specifications or use the Add buttons as an
alternative to dragging. Dragging uses the search result's catalog ID/category;
it does not need a detail request or copy specifications into the computer.

## Bounded desktop workspace

At desktop widths of 1000px and above, the Builder fills the available viewport.
Catalog, draft and properties panels scroll independently. The fixed-component
list has its own height cap, preventing a long build from pushing configuration
controls farther down the page. Header/navigation are compact, product details
are collapsed by default, and instance-name/Add controls precede the product list.

Smaller screens retain the responsive stacked layout and normal page scrolling.
Keeping every field simultaneously visible is not possible on small screens;
all fields remain reachable. Browser zoom can switch to that stacked layout.

## Behavior and boundaries

Fixed drops call the existing picker conversion/generation function. Option drops
share the existing selected-product insertion helper and configuration edit guard.
ModelRef remains a reference; no hardware specifications are copied into the AST.

A gesture retains the dragged product/catalog/snapshot only in memory. A drop must
come from a live local gesture with the same loaded catalog snapshot and active catalog, while
authoring is active and no request or pending component form blocks editing.
Only one insertion is allowed per gesture. Removed option targets are rejected.
External text/files do not create components; file drops on these targets have
their default browser navigation prevented. This is not a file-import feature.

Any successful insertion marks the draft dirty, invalidates validation, and follows
the same save/apply workflow as the buttons. Catalog contents are not changed.
No compatibility, electrical connections, prices, inventory or e-commerce behavior
is inferred from placing a product in the draft.

Changed files: ide/frontend/picker-ui.js, config-ui.js, index.html, style.css;
tests/ide/test_picker.py, drag_ui_smoke.cjs and browser_drag_check.cjs; AGENTS.md, README.md,
docs/IDE_USER_GUIDE.md, DOCUMENTATION_INDEX.md, VISUAL_IDE_INTEGRATION.md,
and Step 15 design/implementation/verification records.

No frozen grammar/AST/engine or backend change, new dependency, commit or freeze.
Native fixed-component drag and bounded desktop layout passed an isolated browser check; broader earlier browser/Mongo checks remain pending.
Stop before Step 16. See [verification](IDE_STEP_15_VERIFICATION.md).

### Builder scrolling update

The desktop page is no longer scroll-locked. Scroll within the catalog, draft or
properties panel to reach its content; short windows also allow normal page
scrolling. Scrolling can continue beyond panel boundaries. Save current work and
refresh to load this CSS update; no backend restart is required.
