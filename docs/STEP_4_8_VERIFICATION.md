# Step 4.8 verification

**Status: COMPLETE AND APPROVED. Date: 2026-11-18 (America/Managua).**

| Runtime | Scope | Result |
|---|---|---|
| Python 3.11.9 | New CLI integration suite | 21 passed in 6.79 s |
| Python 3.15.2 | New CLI integration suite | 21 passed in 6.42 s |
| Python 3.11.9 | CLI plus affected parser/lexer/catalog/resolution/typing/configuration/constraint/AST/project regressions | 619 passed, 1 skipped in 10.45 s |

Affected command:
`pytest tests/cli tests/parser tests/lexer tests/catalog tests/validation tests/typing tests/configuration tests/constraints tests/test_ast.py tests/test_project.py -q`.
The skip was the opt-in live repository test because its test URI was unset. The
unchanged 88 bounded-service tests and benchmark campaign were not repeated. The CLI
tests do exercise default bounded parsing and rejection of a 131073-byte source.
No claim is made that the entire collection ran as one suite.

Separately, the real CLI validated starter-samples-v1 from local MongoDB 9.0.8 using
the bounded parser: nine instances, eight passing constraints, draft/profile_missing,
exit 0. This was read-only; no new collection or catalog write occurred. Local socket
permission was granted to perform that check.

Both existing virtual environments were refreshed with
`pip install --no-deps --no-build-isolation -e .`; no dependencies were added or upgraded.
The first editable build failed because setuptools interpreted braces in the sandbox
temporary path as a variable. Repeating with TEMP/TMP set to .review-build/tmp succeeded.
The installed Python 3.11 hardware-dsl.exe passed the starter complete-mode command
with the explicit illustrative-desktop profile. The Python 3.15 installed command
successfully parsed the starter file. These are command smoke checks, not added pytest
counts. Module invocation is also covered by the automated suite.

The 21 new cases cover AST Decimal/span serialization, draft and complete statuses,
missing/mismatched completion profiles, pipeline stage failures, false versus runtime
constraint outcomes, configuration selections, input failures, sanitized Mongo URI
errors, usage exit codes, human-readable output, subprocess invocation and bounded input.
Review confirmed that no CLI code writes to MongoDB, no completion success is inferred
from constraint success, and parser/semantic logic remains in the earlier modules.

Integrity checks compare 12 frozen SHA-256 entries, three original Step 4.1 documents,
and all earlier source/test files against step_4_7_review.zip. New review package
includes the starter data and a SHA-256 manifest; excludes environments, caches,
temporary builds and credentials.

Limits remain: synthetic data; illustrative completion profiles; whole-snapshot Mongo
storage; no whole-pipeline hard resource guarantee; no non-Windows runtime verification.
No independent external review, commit or separate freeze action is claimed.
