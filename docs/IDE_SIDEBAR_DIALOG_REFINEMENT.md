# Sidebar and dialog refinement

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

## Authorized design and scope

The owner approved a professional sidebar/modal redesign with compact explanatory
text. Keep the current three views, project formats, catalog operations and DSL
contracts. Preserve drafts when navigating or dismissing an editor. Do not introduce
a framework or new backend endpoints. Native dialogs provide modal focus and Escape
behavior; explicit actions, not background clicks, discard or remove data.

## What changed

- Persistent left navigation for Computer Builder, Catalog Manager and Validation.
  At narrow widths it becomes a compact navigation row. Existing hash routes and
  retained form state remain unchanged.
- Two-column Builder: catalog and a wider computer canvas. The permanent properties
  column is removed. Product rows remain directly draggable.
- **Computer settings** dialog holds name/type. Author a computer opens it; existing
  drafts are not reset. Done or Escape closes it and retains changes in the draft.
- **Component editor** dialog opens from its toolbar button or a component's Edit
  action. Close/Escape keeps unfinished fields; reopen to continue. Save component
  validates the form, updates the draft and closes. Discard component form clears
  those pending fields. Pending edits still block Apply and Save project.
- Selecting a catalog product opens a right-side details drawer. Close it to drag
  or add the product. Dragging itself does not open the drawer or fetch details.
- Removing a fixed component opens an explicit confirmation dialog. Keep component
  leaves the draft intact; Remove checks the current draft before deletion.
- Help text is shorter and 11–12px where appropriate. Main controls remain readable
  at 13px; labels, focus outlines, errors and results remain available. No arbitrary
  truncation of editable values or diagnostic messages.
- Compact headers, neutral surfaces, blue active navigation and restrained card
  styling. Panel/list scrolling remains; the page is not scroll-locked.

Configuration/rule authoring stays expandable in the canvas; connection retains
its existing dedicated sign-in area. These were not converted to additional dialogs.
Catalog product removal retains its existing separate editor behavior; the new
confirmation is for fixed computer components only.

## How to use

Save computer and catalog work before refreshing the browser. No backend restart
is required for this update. Use the left sidebar to change pages. In Builder:

1. Author a computer opens Computer settings; enter its name/type and choose Done.
2. Load/search the catalog. Drag a product card or click it for the details drawer.
3. Edit a placed component to open its modal, then Save component.
4. Close/Escape preserves incomplete fields; Component editor reopens them.
5. Apply & review opens Validation. Save project retains the editable definition.

## Verification

Focused Python 3.11 run: **26 passed**, 0 failures, one existing Starlette/HTTPX
warning, 3.14 seconds:

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_frontend.py tests/ide/test_picker.py tests/ide/test_projects.py tests/ide/test_config_authoring.py::test_configuration_ui_handlers_and_pending_edit_guards tests/ide/test_rule_authoring.py::test_rule_ui_callbacks_and_edit_guards tests/ide/test_catalog_admin.py::test_catalog_ui_callbacks -q
node tests/ide/browser_drag_check.cjs
```

The isolated installed-Edge headless check passed native product-row dragging,
long-list scrolling, catalog and short-window page wheel input, sidebar navigation
with retained draft, native Escape, reopening unfinished component fields, saving,
cancel/confirm removal, product drawer opening, and 390px horizontal fit.

Initial drag attempts at the viewport's lower edge failed. The test now centers
the source product within its scroll container before native mouse movement,
avoiding edge auto-scroll during the gesture. That does not establish auto-scroll
drag behavior at every edge. Desktop screenshot reviewed at 1366×900; prior sizes
1366×768, 1024×768 and 1024×600 are exercised by the script. No test touched the
owner's browser session or real catalog. Three temporary browser profiles remained locked during cleanup attempts and were
retained in the system temporary directory. The test harness now requests graceful
Browser.close before terminating its launcher. No normal browser session was stopped.

Actual backend network/deployment, mobile touch dragging, every browser engine,
and earlier live Mongo mirror acceptance are not claimed verified here. No frozen
engine changes, new dependency, publish action, commit, freeze or later milestone.

Files changed: ide/frontend/index.html, style.css, author-ui.js, picker-ui.js,
views.js; tests/ide/browser_drag_check.cjs; this record and documentation/status
links. Existing frontend structure tests continue to cover IDs/event ancestry.
