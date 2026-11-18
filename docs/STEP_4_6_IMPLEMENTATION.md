# Step 4.6 - Constraint evaluation

**Status: COMPLETE AND APPROVED for delivered scope.**
See STEP_4_6_APPROVAL_RECORD.md. Step 4.7 has not begun.

## Modules and use

| Module | Responsibility |
|---|---|
| constraints/evaluator.py | Typed AST interpretation, normalized references, arithmetic/comparison/membership and diagnostics |
| constraints/engine.py | Ordered requirement occurrences, conjunction, ruleset provenance and immutable reports |

All earlier modules and contracts are unchanged. No new dependency, interpreter,
MongoDB adapter or CLI was introduced. Import APIs from these new modules.

After the existing parse -> resolve -> type -> materialize pipeline:

```python
from hardware_dsl.constraints.engine import evaluate_constraints

# typed: ProgramTyping, configuration: successful Step 4.5 MaterializedConfiguration
# units: the same UnitRegistry used throughout the pipeline
report = evaluate_constraints(configuration, typed, units=units)
print(report.passed)
for outcome in report.outcomes:
    print(outcome.occurrence, outcome.status, outcome.message)
    for diagnostic in outcome.diagnostics:
        print(diagnostic.code, diagnostic.message, diagnostic.span)
```

`evaluate_expression(expression, instances, *, units, require_boolean=False)` is the
lower-level API. ExpressionResult contains a value/type or diagnostics, plus a
rounding flag. Values are exact integers, Decimal, strings, bool, None, immutable
arrays/objects or QuantityValue(value, dimension, canonical unit). Check has_errors;
None may be a valid null result, so it is not an error sentinel by itself.

## Evaluation behavior

The existing type checker and name/alias rules run before interpretation. No Python
eval/exec, catalog query or new type/coercion rule is introduced. The evaluator reads
normalized TypedValues from actual instances rather than treating original unitless
spellings or raw catalog quantity objects as runtime scalar values. Unit literals
and referenced measurements normalize into the supplied registry's canonical units.
The caller should retain the same registry throughout the pipeline.

Integer addition/subtraction/multiplication stay exact. Decimal arithmetic, division,
quantity arithmetic and unary signs use local precision-34 ROUND_HALF_EVEN contexts.
Global context is unchanged. Rounding information propagates to expression/outcome
records, including earlier property normalization. Original source, quantities,
catalog records and instance properties are never overwritten.

Operation acceptance remains the Step 4.4 matrix: compatible numeric dimensions,
quantity scaling by scalars, compatible equality and array membership. No compound
units, quantity/quantity division, object equality, string arithmetic or truthiness
coercion is added. Array equality is iterative and does not treat bool as an integer.
AST evaluation is iterative, including long left-associated arithmetic expressions.

Division by zero is EVAL_DIVISION_BY_ZERO; Decimal overflow/nonfinite results are
EVAL_NUMERIC_RANGE. Resolution/type/unit diagnostics retain their codes and source
spans. Invalid normalized input records report EVAL_VALUE_TYPE. Value-conversion
nesting failures encountered during interpretation report EVAL_RESOURCE_LIMIT.
Unexpected programming failures are not silently converted into false requirements.

## Requirements and reports

Every inline require and every applied requirement is reconstructed from the matching
source/typing result in source order. The engine verifies that this agrees with the
materialized requirement list. Mismatched program/provenance yields a diagnostic,
not evaluation of a different program. Empty ruleset definitions are semantic errors,
including unused definitions; independent valid requirements are still evaluated.

RequirementOutcome carries a one-based occurrence number, the original RequireRule,
optional ruleset name and apply span, status, failure message, diagnostics and rounding
flag. Repeated applies produce repeated outcomes with distinct apply provenance.

| Status | Meaning | Declared else-message |
|---|---|---|
| passed | Expression evaluated to Boolean true | Not emitted |
| failed | Expression evaluated to Boolean false | Emitted unchanged |
| error | Resolution/type/unit/runtime failure | Not used as a substitute diagnostic |

Evaluation continues across independent occurrences after failures/errors. Within
one expression it stops at the first runtime failure in deterministic left-to-right
order. The report passes only if there are no program diagnostics and every outcome
passes. No applicable requirements means vacuous constraint success only when there
are no semantic errors. This is not a hardware completion claim.

The report includes an immutable copy of the configuration marked constraints_evaluated
after all occurrences were attempted. That flag means evaluated, not successful;
inspect report.passed/errors/failures. The caller's original configuration remains
unchanged. A provenance/prerequisite rejection leaves the report's configuration
marked unevaluated. Completion status and draft/complete mode are preserved.

## Workstation integration and limitations

The original migrated Titan_Workstation_Pro fixture remains byte-identical. New
`tests/fixtures/constraints/workstation_types.json` and `workstation_catalog.json`
provide controlled property/unit/category data; the catalog has no products because
the fixture uses inline definitions. Passing selections exercise power, chassis fit,
form-factor membership and socket checks. In-memory variants exercise power/chassis/
socket failures and RAM-standard membership. The fixture/PDF is never rewritten.

These are draft constraint demonstrations, not complete certified computers. The
workstation lacks a completion profile and additional complete-build hardware;
constraint success does not upgrade its profile_missing status. Profiles, schemas
and manufacturer data still need application curation.

This evaluator is in-process. It does not inherit the parser's Windows memory/time
guarantees, and no expanded resource benchmark is claimed. MongoDB, persistence,
CLI/report formatting for end users and later deployment work remain outside this
step. Stop before Step 4.7 unless the owner authorizes it.
