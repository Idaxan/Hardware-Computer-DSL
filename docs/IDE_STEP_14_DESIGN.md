# IDE Step 14 — visual workspace redesign

**IMPLEMENTATION AUTHORIZED — 2026-11-21.**

The owner approved beginning the proposed GUI milestone. This step reorganizes
the existing frontend, preserving element IDs, event handling, API contracts,
catalog references, project formats and the frozen DSL engine.

## Layout

- A shared validation setup appears before authoring, so catalog/profile selection
  is available for both editable drafts and imported-source viewing.
- Authoring uses three responsive columns: catalog, computer draft, component
  properties. Configuration and rule editors remain inside the draft column as
  expandable sections. Existing Add/Edit/Remove operations remain unchanged.
- Applied source and results remain a separate, explicitly labeled preview below
  the editable draft. The source inspector remains read-only.
- Catalog maintenance is a separate disclosure below the computer workspace;
  publishing products is distinct from adding product instances to a computer.
- Narrow screens stack panels in DOM reading order. Preserve native focus styles,
  file controls, status announcements, and every existing action.

## Boundaries and verification

No drag-and-drop implementation (Step 15), new project persistence, e-commerce,
new dependencies, grammar changes, commits or freeze. The interactive concept's
example products and simulated validation must not enter production.

Check HTML control IDs and author input-event ancestry after relocation, existing
frontend serving/authentication, project round trips, picker behavior, and the
configuration/rules/catalog UI smoke tests. Browser layout acceptance remains
explicit if not exercised; automated DOM doubles cannot prove visual rendering.
Step 13's browser and live Mongo mirror items remain open, not retroactively passed.

## Authorized refinement — separate views

The owner requested separation before proceeding further with Step 14. Provide
hash-routed Builder, Catalog Manager and Validation views in the existing page.
Retain DOM nodes while navigating so unsaved component forms, computer drafts,
catalog edits and selected options survive. Keep one shared catalog selector;
advanced profiles belong to Validation. Existing save/download and beforeunload
warnings remain; navigation is not persistence across reloads.

Apply & review must parse the draft before opening Validation; pending component
forms block the operation. Actual Validate remains explicit after option/profile
selection. Imported DSL opens Validation, while editable projects open Builder.
Unknown hashes fall back to Builder. No new dependencies or framework.
