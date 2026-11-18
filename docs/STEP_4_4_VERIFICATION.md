# Step 4.4 verification

**Status: COMPLETE AND APPROVED. Date: 2026-11-18.**

Only necessary new tests and affected regressions were run.

| Runtime | Scope | Result |
|---|---|---|
| Python 3.11.9 | `pytest tests/typing tests/catalog tests/validation tests/test_ast.py tests/test_project.py tests/parser tests/lexer -q` | 492 passed in 2.46 s |
| Python 3.15.2 | `pytest tests/typing -q` | 51 passed in 0.52 s |

There are 51 new Step 4.4 cases plus 441 existing affected cases in the first run.
The 88 unchanged bounded-execution tests and resource benchmarks were not repeated.
The project's 580-test collection was not run as one suite. The historical 21-case
prototype is retained in its existing wrapper; it is not counted again separately.

Tests cover exact conversions and original values; unit inference permission and
unitless expression offsets; wrong/unknown dimensions and units; Decimal context
isolation, precision/rounding and numeric failures; primitive/nullable/nested/array
schemas and unknown/missing/duplicate properties; catalog quantity objects and
dynamic registry entries; the arithmetic/comparison/membership matrix, Boolean
requirements and deferred references; and resolved-program integration across
catalogs, inline options, bundles, metadata, rulesets and multiple Constraints blocks.

Code review confirmed that normalization never mutates syntax or catalog records,
schemas stay outside the lexer, expression checking does not evaluate constraints,
and selection/materialization checks are not claimed as implemented. Sample schema
data is explicitly illustrative and does not claim full workstation validation.

Integrity checks compare all prior source/test/fixture files with step_4_3_review.zip,
all 12 frozen SHA-256 entries in STEP_4_2_VERIFICATION.md and the three frozen Step 4.1
documents with their original archive. The Step 4.4 ZIP includes a SHA-256 manifest
and excludes environments, Git metadata, bytecode and generated build artifacts.

No new dependency, interpreter installation, commit, external review or Step 4.5
implementation is claimed. Owner approval follows the conditional authorization
recorded in STEP_4_4_APPROVAL_RECORD.md.
