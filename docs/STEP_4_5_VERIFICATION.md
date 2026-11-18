# Step 4.5 verification

**Status: COMPLETE AND APPROVED. Date: 2026-11-18.**

Testing was limited to new behavior and affected regressions.

| Runtime | Scope | Result |
|---|---|---|
| Python 3.11.9 | `pytest tests/configuration tests/typing tests/catalog tests/validation tests/test_ast.py tests/test_project.py tests/parser tests/lexer -q` | 525 passed in 2.89 s |
| Python 3.11.9 | New configuration tests, after tightening profile-name validation | 33 passed in 0.58 s |
| Python 3.15.2 | New configuration tests | 33 passed in 0.47 s |

The first run consists of 33 new cases plus 492 affected prior cases. The final
small profile-name guard was covered by the focused reruns; unrelated tests were
not repeated. The unchanged 88 bounded-execution tests/benchmarks were not rerun.
The project's 613-test collection was not executed as a single suite. The original
21-case prototype remains inside its existing wrapper test and is not counted twice.

Coverage: catalog/inline/bundle modes; quantities and explicit/prefix/fallback names;
option pricing metadata separation; immutable products/instances; source ordering;
selection bounds, unknown/duplicate selections and empty groups/bundles; conflicting
modes and invalid unselected options; active collisions; pre-expansion instance
budget; active reference/type errors; repeated applies/multiple Constraints blocks;
draft/complete states, missing/mismatched profiles, graphics alternatives and absent
Server completion data. Literal false requirements demonstrate that truth evaluation
has not accidentally entered this step.

Code review confirmed all-or-nothing results, no product/AST mutation, no automatic
selection or collision renaming, no huge-quantity allocation before the budget check,
and no silent completion claim when a profile is absent. Profile examples are clearly
illustrative; a successful profile is not compatibility validation.

Integrity checks compare prior source/test/fixture bytes against step_4_4_review.zip,
the 12 frozen SHA-256 entries in STEP_4_2_VERIFICATION.md and the three frozen Step 4.1
documents against their original archive. The Step 4.5 archive includes a SHA-256
manifest and excludes environments, Git metadata, caches and build artifacts.

Historical PDFs were read without modification. No new dependencies, interpreters,
commits, independent external review or Step 4.6 implementation is claimed.
