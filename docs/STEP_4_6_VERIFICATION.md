# Step 4.6 verification

**Status: COMPLETE AND APPROVED. Date: 2026-11-18.**

Testing was limited to the new behavior and affected pipeline regressions.

| Runtime | Scope | Result |
|---|---|---|
| Python 3.11.9 | `pytest tests/constraints tests/configuration tests/typing tests/catalog tests/validation tests/test_ast.py tests/test_project.py tests/parser tests/lexer -q` | 570 passed in 3.38 s |
| Python 3.11.9 | Final new constraint suite, including added overflow/long-expression coverage | 47 passed in 2.08 s |
| Python 3.15.2 | Final new constraint suite | 47 passed in 2.02 s |

The broad run contained 45 new cases and 525 affected existing cases. Two additional
focused cases were then added and all 47 new cases passed on both runtimes; production
code did not change after the broad run. The unchanged 88 bounded-execution tests and
resource benchmarks were not repeated. The project's current 660-test collection was
not executed as one suite. Historical probe cases are not counted twice.

Coverage includes scalar/measured arithmetic and precedence; comparisons and array
membership/equality; exact integers, local Decimal context and rounding; normalized
references including inferred property units and catalog quantities; nullable values;
type/unit/resolution errors versus false results; division by zero and overflow;
iterative long-expression handling; repeated apply provenance, all Constraints blocks,
empty/unused rulesets and continuation after independent errors; immutable reports
and source-provenance rejection.

The unchanged migrated workstation produces four passing constraint outcomes for
matching choices. A controlled in-memory variant produces three ordinary failures
(power, chassis and socket), without semantic errors. RAM variants pass/fail the
declared memory-standard membership requirement. All remain draft configurations
with missing completion profiles; no full-computer validation is claimed.

Code review checked use of normalized values rather than original quantity spellings,
absence of Python eval/exec, local Decimal contexts, deterministic occurrence order,
false/error separation and no mutation or completion-status upgrade.

Integrity compares all prior source/test/fixture bytes against step_4_5_review.zip,
the 12 frozen SHA-256 entries in STEP_4_2_VERIFICATION.md and the three frozen Step 4.1
documents against their original archive. The Step 4.6 archive has a SHA-256 manifest
and excludes environments, Git metadata, caches and build artifacts.

No new dependency, interpreter, commit, independent external review, resource
guarantee or Step 4.7 implementation is claimed.
