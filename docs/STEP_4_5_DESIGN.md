# Step 4.5 - Configuration engine

Status: IMPLEMENTED AND APPROVED; focused checks passed. See STEP_4_5_APPROVAL_RECORD.md.

## Decisions and boundaries

Consume successful Step 4.3/4.4 results. `materialize_configuration(typing,
computer_name, selections, *, units, mode="draft", profile=None, max_instances=10000)`
takes an exact computer name and a mapping from group names to sequences of option
names. Missing groups mean no selections; never choose an option automatically.
Pass the same unit registry used for Step 4.4 when rechecking active expressions.
Reject unknown/duplicate selections and invalid group bounds. Both bounds default
to 1 and must satisfy 0 <= min <= max <= option count. Draft mode relaxes hardware
completion only, not selection bounds or malformed declarations.

Validate every option definition, including unselected options. Exactly one mode:
ModelRef; nonempty Components bundle; or Category plus object Specifications.
Bundle entries are single catalog/inline components, never nested bundles.
Quantities are positive integers, default 1. Bundle quantities and naming directives
belong to entries; reject those directives on the bundle wrapper rather than guess
how they combine. PriceDelta stays option metadata and is not copied into hardware.

Instance and InstancePrefix are mutually exclusive. Instance requires Quantity 1.
Names/prefixes use DSL identifier spelling and exclude fixed reserved keywords.
An explicit Instance takes precedence over the declaration's fallback name; an
InstancePrefix always generates prefix_1 ... prefix_N. Without either, fixed
declarations use their identifier; single options use Group_Option; bundle entries
use Group_Option_entryIndex. Quantity 1 keeps that fallback; larger quantities append
_1 ... _N. Source order determines output order, not selection-input ordering.
Reject every collision, including fixed/selected and underscore-derived collisions;
never overwrite hardware, silently deduplicate or append a guessed suffix.

Compute selected instance totals before expansion. A configurable default budget of
10,000 instances prevents huge Quantity literals from exhausting memory. Exceeding
this operational budget is distinct from an invalid DSL quantity; no truncation.
This is a materialization budget, not an expansion of the parser's resource policy.

Instances are separate immutable records with actual name, category, optional catalog
ID, source provenance and typed properties. Reuse immutable normalized values without
changing catalog products/ASTs. All-or-nothing materialization: failures return no
partial configuration. Provide active-reference views with intrinsic fields and a
Specifications wrapper when that name is not an actual intrinsic field. Recheck
applicable inline/applied requirement types against actual instances; preserve every
apply occurrence and Constraints block. Do not evaluate requirement truth values.

## Completion profiles

Implement caller-supplied named Desktop/Laptop/Server profiles with category minimum
counts and named capabilities expressed as alternatives: category presence or an
explicit Boolean property flag. This supports graphics capability without requiring
a discrete GPU when an integrated capability is present. No arbitrary expressions
are executed by completion checks.

The historical domain PDF, page 3, names motherboard/CPU/RAM/SSD minima and both
integrated/discrete graphics concepts. It is not a machine-readable per-computer
profile; the frozen Phase 3 baseline takes precedence. Supply clearly illustrative
Desktop/Laptop JSON examples using those concepts. They are not authoritative vendor
profiles or full hardware validation. Do not invent a Server profile. Missing or
mismatched profiles cannot establish completed-mode success.

Report completion as not_checked, profile_missing, incomplete or satisfied. Draft
materialization may return an incomplete result with that status. Complete mode
requires a matching satisfied profile. Constraints remain unevaluated even then;
no result is named "fully validated hardware". Profiles/graphics flags must align
with caller-registered categories/property schemas.

## Necessary checks

Exercise catalog/inline/bundle options, explicit and fallback names, quantities,
selection bounds, invalid unselected definitions, collisions, expansion budget,
catalog/AST preservation, active aliases/reference typing, multiple applies,
draft/complete behavior, missing Server profile and graphics alternatives.
Run new tests with affected regressions on Python 3.11, and new tests on the newer
runtime. Preserve all existing source/contracts. Stop before Step 4.6.
