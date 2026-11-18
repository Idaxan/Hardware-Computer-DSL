# Computer Hardware DSL — Proposed Phase 4: Local Python Implementation

**Version:** 0.4

**Status:** STEP 4.1 APPROVED AND FROZEN; STEPS 4.2-4.8 COMPLETE AND APPROVED FOR DOCUMENTED SCOPE

The project owner approved and froze Step 4.1 after independent review; see
`STEP_4_1_APPROVAL_RECORD.md`. Earlier review-status wording in the frozen Step 4.1
documents is historical and is superseded by that record, not rewritten.
The owner subsequently authorized Step 4.2 implementation using the reviewed design
and test plan, including the lexical profile and narrow grammar-resource packaging change.
See `STEP_4_2_IMPLEMENTATION.md` and `STEP_4_2_VERIFICATION.md` for delivered scope,
test evidence and limitations. Earlier proposal headings remain historical.
Step 4.2 is not frozen; later stages and new dependencies/interpreters remain unauthorized.

## Goal

Create a locally runnable DSL toolchain on the user's PC that loads `.dsl` source, parses it into an AST, resolves hardware references from an extensible repository, validates types/units and configuration selections, evaluates compatibility constraints, and produces intelligible diagnostics.

## Proposed sequence and approval gates

| Step | Deliverables | Completion evidence |
|---|---|---|
| 4.1 Project architecture and AST contracts | Python module map, AST class inventory, parser selection, fixture plan | Reviewed diagrams and approved schemas |
| 4.2 Lexer and parser | Lexer, parser, AST source spans, syntax diagnostics | Tests against approved grammar and migrated syntax cases |
| 4.3 Catalog and name resolution | JSON repository, stable `ModelRef`, scopes, forward references | Missing/duplicate/ambiguous reference tests |
| 4.4 Type and unit validation | Primitive types, semantic types, normalization, property schemas | Property and unit conversion tests |
| 4.5 Configuration engine | Selection limits, option bundles, quantities, instance naming | Valid/invalid option materialization tests |
| 4.6 Constraint engine | Expression evaluator, ruleset application, failure reporting | PSU, socket, memory, chassis fit examples |
| 4.7 MongoDB repository adapter | Persistent catalog implementation, migration/import/export strategy | Repository contract tests against both backends |
| 4.8 CLI and end-to-end validation | `validate`/`parse` commands, docs, sample programs | Reproducible local run and regression suite |

## Selected technology direction for Step 4.1

- Python 3.11 or newer.
- Lark parser toolkit; retain Earley mode for early conformance testing, evaluate LALR only if grammar conflict analysis supports it.
- Dataclasses for initial AST nodes; source spans attached for diagnostics.
- `pytest` for production tests, with the provided 21-case probe as reference fixtures.
- JSON-backed catalog repository first, MongoDB adapter after the core engine.
- Local CLI entry point before any GUI, web backend, or e-commerce integration.
- Git repository and `AGENTS.md` to preserve approval/freeze boundaries.

**Step 4.1 contracts remain frozen. Step 4.2 implementation awaits independent review.**

## Next approval gate

Review and explicitly approve the Step 4.2 implementation before freezing it.
Preserve the frozen Phase 2/3 specifications and Step 4.1 contracts. Steps 4.3–4.8
remain unauthorized. Follow-up tests pass on Python 3.11.9 and 3.15.2; see
`STEP_4_2_RUNTIME_RESOURCE_REVIEW.md` for remaining resource concerns.

## Bounded execution follow-up

The owner approved `STEP_4_2_RESOURCE_POLICY.md` and authorized enforcement design
on 2026-11-17. `STEP_4_2_BOUNDED_EXECUTION_DESIGN.md` was subsequently approved, including its
transport and aggregate job limits. Enforcement is now implemented; see
`STEP_4_2_BOUNDED_EXECUTION_IMPLEMENTATION.md` and its verification report. Step 4.2 remains
unfrozen and Steps 4.3-4.8 remain unauthorized.

## Step 4.2 closure - 2026-11-18

The owner approved the delivered parser and bounded-execution scope and directed
closure with necessary testing only. See `STEP_4_2_APPROVAL_RECORD.md`; it supersedes
earlier awaiting-review text above. Step 4.3 remains unauthorized. No separate
freeze action is recorded.

## Step 4.3 closure - 2026-11-18

The owner authorized implementation and conditionally approved working deliverables.
Focused checks passed; Step 4.3 is COMPLETE AND APPROVED. See
`STEP_4_3_APPROVAL_RECORD.md` for scope and `STEP_4_3_VERIFICATION.md` for evidence.
This supersedes earlier Step 4.3 authorization wording above. Stop before Step 4.4;
no separate freeze action or later-step authorization was given.

## Step 4.4 closure - 2026-11-18

The owner authorized Step 4.4 and conditionally approved working deliverables.
Focused checks passed; Step 4.4 is COMPLETE AND APPROVED. See
`STEP_4_4_APPROVAL_RECORD.md` and `STEP_4_4_VERIFICATION.md`. This supersedes earlier
authorization wording above. Stop before Step 4.5; no separate freeze action or
later-step authorization was given.

## Step 4.5 closure - 2026-11-18

The owner authorized Step 4.5 and conditionally approved working deliverables.
Necessary checks passed; Step 4.5 is COMPLETE AND APPROVED. See
`STEP_4_5_APPROVAL_RECORD.md` and `STEP_4_5_VERIFICATION.md`. This supersedes earlier
authorization wording above. Stop before Step 4.6; no separate freeze action or
later-step authorization was given.

## Step 4.6 closure - 2026-11-18

The owner authorized Step 4.6 and conditionally approved working deliverables.
Necessary checks passed; Step 4.6 is COMPLETE AND APPROVED. See
`STEP_4_6_APPROVAL_RECORD.md` and `STEP_4_6_VERIFICATION.md`. This supersedes earlier
authorization wording above. Stop before Step 4.7; no separate freeze action or
later-step authorization was given.

## Step 4.7 authorization

The owner authorized Step 4.7 implementation and conditional approval after necessary
checks. The snapshot adapter and local contract checks are implemented; real MongoDB
verification remains pending. See `STEP_4_7_DESIGN.md`, `STEP_4_7_IMPLEMENTATION.md`
and `STEP_4_7_VERIFICATION.md`. This supersedes older authorization wording. Stop
before Step 4.8; no separate freeze action is authorized.

## Step 4.7 closure - 2026-11-18

The owner authorized PyMongo installation and use of local MongoDB at localhost:27017.
Necessary local and live tests passed, satisfying conditional approval for the delivered
snapshot adapter. Step 4.7 is COMPLETE AND APPROVED; see STEP_4_7_APPROVAL_RECORD.md.
This supersedes earlier pending-verification wording. No separate freeze action was
requested. Step 4.8 remains NOT AUTHORIZED; work stops here.

## Step 4.8 closure - 2026-11-18

The owner authorized the CLI and conditional approval after necessary checks.
Module/installed commands, focused integration tests, affected regressions and a real
MongoDB CLI read passed. Step 4.8 is COMPLETE AND APPROVED; see its implementation,
verification and approval records. This supersedes earlier authorization text.
The Phase 4 implementation sequence is complete for its documented scope. No separate
freeze action or subsequent phase is authorized. Work stops here.
