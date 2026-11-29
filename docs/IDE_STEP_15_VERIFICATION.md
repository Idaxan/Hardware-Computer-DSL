# IDE Step 15 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

Final focused run on Python 3.11: **24 passed, 0 failed, 0 skipped, 1 existing
Starlette/HTTPX deprecation warning, 2.55 seconds**.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_frontend.py tests/ide/test_picker.py tests/ide/test_projects.py tests/ide/test_config_authoring.py::test_configuration_ui_handlers_and_pending_edit_guards -q
```

The new drag handler test executes the real picker/configuration modules with DOM
and DataTransfer doubles. It checks fixed/button and bundle/button equivalence,
quantity/prefix defaults, duplicate/empty names, single-use gestures, foreign files,
stale model/catalog/snapshot, busy/pending/inactive-author guards, drag cancellation,
and removed options. Existing checks cover markup/event ancestry, navigation,
static routes, project round trips, picker integration and configuration handlers.

An initial direct Node invocation used a relative module path and failed before
executing assertions. The harness now resolves its input path; the final pytest
run above passed. JavaScript syntax checks passed. No full engine rerun was needed.

All 12 protected baseline hashes and 80 Phase 4 checkpoint source/test files
matched. Documentation links resolved; git diff --check passed with existing
line-ending warnings only.

## Owner browser acceptance still required

Try a real mouse drag from the selected-product handle to Fixed components and an
expanded option; compare with the Add buttons. Check scrolling, focus and layout
on the usual screen size. Verify an unfinished form blocks dragging, then save or
discard it and retry. Apply, validate, save/reopen and check the same components.

No actual browser drag, mobile touch behavior or live Mongo mutation was exercised.
DOM doubles do not establish native drag usability. Earlier Step 13/14 browser and
Mongo limitations remain open. Step 16, commit and freeze have not started.

## Product-card and viewport correction — 2026-11-21

Supersedes the handle-based instructions above. Final focused pytest rerun:
**24 passed, 0 failed, 1 existing warning, 2.46 seconds**. The handler test now
starts on the actual product-row binding, including a drag without preselection.

Additional command: `node tests/ide/browser_drag_check.cjs` — **PASS**.
Uses installed headless Edge with a new temporary profile and fixture HTTP catalog;
no new dependency, real catalog modification or interaction with the owner's
browser session. Native CDP mouse movement/press/release dragged the actual product
card without preselection and produced the expected ModelRef. After adding 30
components, geometry checks confirmed all three panels remained within 1366×768
and 1024×768 viewports, the document did not grow vertically, and the fixed list
scrolled internally. Browser and fixture server stopped; temporary profile removed.

This checks real browser drag/layout, not production backend integration or live
Mongo. Bundle drag guards remain covered by DOM tests; native bundle drag, touch
and other browser engines are not claimed verified. Earlier broad release acceptance
items remain open. Work stops at this correction; no next milestone or freeze.

## Builder scrolling correction — 2026-11-21

Removed the desktop body overflow lock and scroll containment. The desktop main
area now has a 720px minimum height, so shorter windows can scroll the page while
normal-height windows retain compact panels. The browser acceptance script passed
with native wheel input: catalog panel scroll at desktop size and page scroll at
1024×600, plus the prior product drag/30-component/1366×768/1024×768 checks.
This CSS-only correction did not require repeating the Python regression suite.
The isolated browser used fixture catalog data and left the user's browser alone.
No next step started.
