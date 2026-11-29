# IDE Step 14 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

## Necessary automated checks

Python 3.11, focused run: **24 passed, 0 failed, 1 existing Starlette/HTTPX
deprecation warning, 2.51 seconds**.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_frontend.py tests/ide/test_picker.py tests/ide/test_projects.py tests/ide/test_config_authoring.py::test_configuration_ui_handlers_and_pending_edit_guards tests/ide/test_rule_authoring.py::test_rule_ui_callbacks_and_edit_guards tests/ide/test_catalog_admin.py::test_catalog_ui_callbacks -q
```

The new structure test checks unique IDs, balanced markup, and parent relationships
required by delegated authoring events. Existing tests cover static serving and
authentication, picker/project round trips, validation after reopen, and UI handler
smoke checks for configurations, rules and catalog maintenance. These are not
browser-rendering tests. No full engine rerun was necessary for HTML/CSS changes.

## Owner browser acceptance

Use any preferred modern browser. Save work before refreshing, then:

- Check wide and narrow layouts, readable fields and keyboard focus on file controls.
- Add a catalog product, Edit/Save its properties, Apply/Validate, save and reopen.
- Expand the configuration/rule sections and verify their controls remain usable.
- Inspect the applied model and results separately from the editable draft.
- Confirm catalog maintenance is accessible below the preview.

No browser automation or live Mongo mutation was performed in this step. The prior
Step 13 browser and mirror limitations remain open. Implementation approval does
not assert that these acceptance items passed. No Step 15 implementation started.

## Integrity review

All pre-existing HTML IDs were retained, and frontend JavaScript matches the
Step 13 review package byte-for-byte. All 12 protected baseline hashes and 80
engine checkpoint source/test files matched. Step 14 documentation links resolved.

## Separate-page refinement — final run

The initial single-screen checks above are historical. Final focused run using
that same pytest command: **25 passed, 0 failed, 0 skipped, 1 existing warning,
2.52 seconds**, Python 3.11. The additional test executes views.js with a DOM
double and checks unknown hashes, page visibility, selected navigation, focus,
retained draft fields, back/forward hash handling and dirty indicators.

The structure test additionally checks that authoring, catalog management and
validation controls belong to their intended views; Active catalog stays shared.
Static route coverage includes views.js with the existing CSP and no-store headers.
Frontend JavaScript now changes in app.js/author-ui.js plus views.js; the earlier
byte-for-byte JavaScript statement applies only to the initial layout revision.

Actual browser navigation, layout and file dialogs still require owner acceptance.
The DOM double does not prove browser history or rendering behavior. No live Mongo
writes, dependency installs, commits or freeze were performed.
