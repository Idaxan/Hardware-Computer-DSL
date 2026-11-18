# Step 4.3 - Catalog and name resolution

Status: IMPLEMENTED AND APPROVED; focused checks passed. See STEP_4_3_APPROVAL_RECORD.md.
Authorization: owner instruction on 2026-11-18 to complete Step 4.3, use necessary
testing only, approve working delivered scope and stop before the next step.

## Design and decisions

Preserve the frozen grammar, AST and existing parser. Add records under `domain`,
a read-only repository protocol and JSON implementation under `catalog`, and name
resolution under `validation`. No new dependencies or MongoDB connection.

JSON version 1 contains `schema_version: 1`, `categories` and `models` arrays.
Category records have `name` and optional `description`. Product records have
globally unique nonempty `id`, `name`, `category`, `specifications` object and
optional `manufacturer`. Exact, case-sensitive IDs are supplied by catalog authors,
never derived from names or renumbered. Reject duplicate IDs, category names, JSON
keys, unknown envelope/record fields, unknown product categories and malformed
record shapes. Preserve decimal numbers with Decimal. Specifications remain raw
JSON data; `{ "value": 120, "unit": "W" }` is a fixture convention, not unit typing.
Deeply immutable records prevent resolution from editing catalog specifications.

Repository interface: `categories()`, `get_category(name)`, `get_model(model_id)`.
Lookups return a record or None; loading errors are distinct from DSL resolution
diagnostics. This interface can support a future MongoDB adapter without database
objects leaking into AST records. Inline definitions never invoke persistence.

Static resolution first collects declarations, then binds all ModelRef/apply uses.
Namespaces follow Phase 3: computer names and rulesets are separate program
namespaces; fixed component names and group names are separate model namespaces;
option names are group-local. Property/object-key duplicates are diagnosed locally.
Duplicate candidates are never silently selected. All Constraints blocks are visited
in order; repeated applies remain separate bindings without evaluating requirements.

Catalog lookups inspect fixed components, single-reference options and direct entries
of Components bundles. A nested object merely containing a property named ModelRef
is not automatically a catalog declaration. Register categories as data and check
declared categories against catalog products. Detect explicit Specifications or known
intrinsic-property overrides; never merge any inline values over catalog records.
Unknown-property policy, full option-mode validation and metadata typing belong to
later steps. Resolve metadata shapes only as far as required to perform lookup.

Return immutable binding records and diagnostics with source spans, retaining the
original AST. Expression references are explicitly deferred, including references
inside reusable rulesets: selected active instances are not yet known.

Provide a separate `resolve_reference(reference, instances)` function for an explicit
caller-supplied active-instance view. It resolves exact names or category aliases,
then walks nested properties. Deduplicate the same named/category target; reject
multiple candidates, including a name/category collision that identifies different
instances. Do not invent silent alias precedence. Duplicate active names are errors.
The supplied property view is authoritative: no implicit Specifications flattening,
catalog merge, selection, quantity expansion or instance-name generation occurs here.
This allows selected-instance resolution later without prematurely binding aliases.

## Necessary acceptance checks

Focused tests cover repository shape/duplicate errors, immutable exact lookups and
Decimal preservation; declaration scopes, forward rulesets, missing/ambiguous names,
catalog references in all three contexts, registered dynamic categories, inline
locality and overwrite protection; deferred references and supplied active-instance
lookup with missing/ambiguous/nested properties. Run the new tests with existing
AST/parser regressions on Python 3.11, and focused tests on the available newer
runtime. Do not repeat unrelated resource benchmarks. Verify frozen-file integrity.

## Boundaries

No type/unit validation, option selection/materialization, quantity validation,
requirement evaluation, completion profiles, CLI or database writes. Resolution
success is not full hardware validation. Step 4.4 and later remain unauthorized.
