# Step 4.6 - Constraint evaluation

Status: IMPLEMENTED AND APPROVED; necessary checks passed. See STEP_4_6_APPROVAL_RECORD.md.

## Scope and decisions

Add an expression evaluator and requirement-reporting engine under constraints.
Consume immutable Step 4.5 configurations and the matching Step 4.4 typing result.
Preserve all prior code, frozen grammar/AST contracts, PDFs and migrated syntax.
No MongoDB, CLI or new dependencies.

`evaluate_expression(expression, instances, *, units, require_boolean=False)` first
uses the existing type checker, then evaluates the AST without Python eval/exec.
Use normalized TypedValue data, not original catalog/AST spellings, for references.
Resolve names/category aliases using the existing ambiguity rules. Normalize unit
literals and reference measurements into the supplied registry's canonical units;
pass the same registry throughout the pipeline.

Retain the approved Step 4.4 operation matrix: exact integer +, - and *; Decimal
scalar division; compatible measured addition/subtraction/ordering; quantity scaling
by scalars; compatible equality and array membership. No compound units, string
arithmetic, object equality or truthiness coercion. Bare numbers remain unitless.
Decimal arithmetic uses a fresh precision-34 ROUND_HALF_EVEN context; retain a
rounding flag and never change global context. Reject division by zero, nonfinite
or overflowing arithmetic with source diagnostics, not false requirement results.

`evaluate_constraints(configuration, typing, *, units)` verifies matching provenance,
reconstructs each applicable requirement occurrence in source order and checks it
against the materialized requirement list. Keep repeated applies separate and record
their application spans/ruleset names. Diagnose empty ruleset definitions, including
unused definitions, without suppressing independent valid requirements.

Each occurrence reports passed, failed or error. Only failed (Boolean false) uses
the DSL else-message. Errors retain structured resolution/type/unit/runtime diagnostics.
Continue across independent requirements after false results or runtime errors; use
deterministic fail-fast evaluation inside one expression. All applicable requirements
conjoin: any failed/error outcome or program diagnostic prevents constraint success.
Zero applicable requirements pass vacuously only when no semantic diagnostics exist.

Return a separate report plus an immutable copy of the configuration marked as
evaluated after all occurrences were attempted. Never mutate the caller's original
configuration. Constraint success does not establish hardware completion: report the
existing completion state separately, and do not upgrade a draft/missing profile.

## Necessary verification

Test arithmetic/units/comparison/membership, normalized references, Decimal isolation,
false versus runtime/type/resolution failures, empty rulesets, multiple Constraints,
repeated applies and continuation. Use the unchanged migrated workstation syntax
with a clearly controlled schema/category fixture for passing choices and socket,
power/chassis failure variants; add RAM membership coverage. These examples remain
draft configurations, not completed validated computers.

Run new tests plus affected pipeline regressions on Python 3.11, and new tests on the
available newer runtime. Do not repeat unrelated process/resource benchmarks.
Verify frozen/prior-file integrity, document approval if checks pass, and stop before
Step 4.7. Evaluation is in-process and does not inherit parser OS resource guarantees.
