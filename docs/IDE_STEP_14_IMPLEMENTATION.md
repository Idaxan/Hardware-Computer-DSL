# IDE Step 14 — separate workspace pages

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

This refinement supersedes the initial single-screen Step 14 layout. The owner
requested separate computer creation, catalog management and validation pages
before proceeding further. Step 15 has not started.

## Pages and navigation

- **Computer Builder** (`#/builder`): catalog picker, computer draft, fixed
  components, configuration/rule editors and component properties. Click Author
  a computer or Open project to start editing.
- **Catalog Manager** (`#/catalog`): edit reusable products/categories, review,
  export, publish JSON revisions and copy to MongoDB. Computer project saves do
  not save this separate catalog draft.
- **Validation** (`#/validation`): type/unit and completion profiles, mode,
  configuration selections, Validate computer, applied-model cards, read-only
  source, diagnostics, materialized instances and inspector.

These are hash-routed views in one frontend, not separate server-rendered documents.
Navigation changes visibility without recreating DOM nodes or resetting drafts.
Back/forward updates the active view; unknown routes normalize to Builder. Native
links expose the active page with aria-current, and navigation focuses its heading.
The shared toolbar and Active catalog selector remain visible on every page.
There is exactly one catalog selector, preventing conflicting picker/validation
selections. A status line shows the editable computer name and unsaved project or
catalog changes. Existing beforeunload warnings remain in force.

## Build → review → validate

1. Start the backend and connect. Choose the Active catalog above the navigation.
2. Open Computer Builder and Author a computer, or Open project.
3. Load/search the catalog, add products and finish component edits with Save
   component. Expand configurations or compatibility rules as needed.
4. Click **Apply & review**. Pending component forms block this action. A successful
   parse opens Validation; syntax diagnostics also open there. Network/generation
   failures retain the current page and display the error notice.
5. Choose profiles/mode and configuration options, then **Validate computer**.
   Validation is intentionally explicit: applying a draft rebuilds option controls,
   so select the intended options afterward.
6. Return to Builder to fix issues. Draft/profile/catalog changes invalidate old
   results and disable validation for dirty drafts until Apply & review succeeds.
7. Save project to retain editable work across browser restarts. Page switching is
   not autosave; browser refresh still loses unsaved work.

Open .dsl and Load starter lead to Validation because those sources are read-only.
Open project and Author a computer lead to Builder. Catalog Manager remains a
separate task; selecting a product for a computer does not edit its catalog record.

## Running the update

Save computer and catalog work first. Stop the old backend with Ctrl+C in its own
terminal, then run `.\Start-IDE.cmd` and reconnect with its current token.
A backend restart is needed this time because the new views.js asset has a new
explicit static route. Refresh the browser after restart. Any preferred modern
browser can be used; Edge is not required.

## Changed files and limits

Frontend: index.html, style.css, app.js, author-ui.js and new views.js. Backend:
src/hardware_dsl_ide/app.py adds only the views.js public static asset route using
existing CSP/no-store headers. Tests: test_frontend.py and views_ui_smoke.cjs.
Documentation: Step 14 design/implementation/verification, IDE_USER_GUIDE.md,
README.md, AGENTS.md, DOCUMENTATION_INDEX.md and VISUAL_IDE_INTEGRATION.md.

No framework, dependency installation, API schema, project format, frozen engine,
grammar or AST change. No drag and drop, new persistent CRUD, e-commerce, commit
or freeze. Browser visual/file-dialog acceptance and Step 13's live Mongo mirror
check remain pending. See [verification](IDE_STEP_14_VERIFICATION.md).
