# Step 4.3 verification

**Status: COMPLETE AND APPROVED. Date: 2026-11-18.**

Testing was limited to the new behavior and affected regressions, as requested.

| Runtime | Command/scope | Result |
|---|---|---|
| Python 3.11.9 | `python -m pytest tests/catalog tests/validation tests/test_ast.py tests/test_project.py tests/parser tests/lexer -q` | 441 passed in 2.51 s |
| Python 3.15.2 | `python -m pytest tests/catalog tests/validation -q` | 43 passed in 0.39 s |

There are 43 new tests and 398 unchanged AST/parser/lexer regressions in the first
run. The historical 21-case probe remains inside its existing wrapper test; it is
not counted as 21 additional pytest items. Unchanged Windows execution tests and
resource benchmarks were not repeated. The whole project's 529-test collection
was not run as a single suite in this step.

Coverage includes JSON record/identity errors, exact lookups, Decimal and nested
immutability; forward applies and all Constraints blocks; duplicate scope names,
source-related diagnostics, missing/ambiguous rulesets, ModelRef in fixed/options/
bundle contexts, dynamic categories, inline locality and overwrite protection;
deferred references and supplied active-instance ambiguity/missing/nested properties.

Code review checked that catalog reads never persist inline components, bindings
do not mutate AST/catalog data, arbitrary nested ModelRef keys are not interpreted
as declarations, and selection/type/unit checks are not claimed as implemented.

Integrity is checked against the prior Step 4.2 ZIP for all existing source/tests,
the 12 frozen SHA-256 entries in STEP_4_2_VERIFICATION.md, and the three frozen
Step 4.1 architecture/AST/verification documents in their original review ZIP.
The Step 4.3 review archive contains a SHA-256 manifest and excludes environments,
Git metadata, bytecode caches and generated build artifacts.

The demo catalog is synthetic. No external catalog, MongoDB integration, exhaustive
semantic validation, resource benchmark or independent external review is claimed.
