# Inline validation and compact catalog editing

Status: implemented — awaiting owner review, updated 2026-11-24.

## Design

Catalog specifications are data. Adding a product does not create compatibility
rules. Type/unit checks use the selected profile; complete-mode requirements use
the selected completion profile; compatibility checks evaluate declared require
rules and applied rulesets. The UI must not imply that unmodeled checks passed.

Use compact, responsive fields for catalog identity and specifications. Preserve
multiline strings and exact numeric text. Add accessible field errors for required
identity fields and malformed values, with a summary for errors returned by the
server. Local feedback supplements authoritative server checks.

On the Validation page, display hardware referenced by each failed requirement,
including active configuration instances. Use existing reference resolution and
source spans; never guess blame from a diagnostic message. Highlight declarations
containing diagnostics and label referenced hardware as involved in a failed rule,
not necessarily defective. Clear highlights when validation becomes stale.

Keep grammar, AST and domain validation contracts unchanged. Do not change catalog
records, publish revisions, add dependencies, commit, or expand the catalog here.

## Verification plan

Run focused IDE tests for catalog review, validation, and frontend integration.
Check actual browser layout at desktop/mobile sizes and field errors, failed-rule
hardware labels, source navigation, and clearing stale feedback with fixture data.
Record actual results and any limitations below before reporting completion.

## Changes and evidence

- Catalog identity fields use compact text inputs in two columns, collapsing on
  narrow screens. String/description values remain small resizable textareas.
  Exact numbers remain text to preserve precision.
- Catalog/component fields show accessible inline messages on blur/invalid input;
  catalog Review checks identity fields across products and selects the first
  invalid product. Server type errors select the implicated product with a message.
- Failed requirements include `hardware` presentation metadata from the existing
  reference resolver. The UI lists names/categories/catalog IDs, links to source,
  and highlights containing cards. Unresolved references are not guessed.
- Diagnostic source spans highlight containing declarations. Configuration failures
  and missing completion requirements remain explicit messages; there may be no
  hardware card to highlight for absent hardware. Missing completion profile also
  highlights its selector. New edits/selections clear stale result highlights.
- No declared requirements produces a warning that compatibility was not checked.
  This does not change the core engine's result.

Python 3.11 focused run: **75 passed**, zero failures, covering validation,
catalog administration, frontend integration and authoring. One new test initially
used GiB with the synthetic profile (which defines GB); corrected the fixture,
then the full focused run passed. An additional tutorial integration test passed:
all three choices, temporary publication, missing selection, and false socket rule.
Total **76 passing tests across those runs**. Existing HTTPX/Starlette deprecation
warning remains; no dependency was installed.

The isolated headless Edge check `tests/ide/browser_feedback_check.cjs` could not
start its browser (startup timeout), so rendered desktop/mobile acceptance remains
unverified. It did not connect to or mutate the owner's IDE/catalogs. Its temporary
profile could not be removed and was left in the system temporary directory.

The UI now has checks for common catalog/component fields; it does not implement
per-field mapping of every configuration/rule/server diagnostic. Server validation
remains authoritative. No claim of exhaustive physical compatibility is added.

## Try it

Save browser drafts, restart the backend with Start-IDE.cmd, then refresh and
reconnect. In Catalog Manager load a copy, blank its Product name, and leave the
field: an inline required message should appear. Correct it to clear the message.
No publication is needed for this check.

Follow [the three-option desktop walkthrough](DESKTOP_THREE_OPTIONS_WALKTHROUGH.md)
for a complete creation/publication exercise and a deliberately failing rule.
