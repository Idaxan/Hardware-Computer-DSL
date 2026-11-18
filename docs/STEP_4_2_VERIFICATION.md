**Current status: COMPLETE AND APPROVED.** See `STEP_4_2_APPROVAL_RECORD.md` (2026-11-18), which supersedes earlier awaiting-review text below. No separate freeze action is recorded.

# Step 4.2 — Verification report

**Status: IMPLEMENTED — AWAITING INDEPENDENT REVIEW AND APPROVAL**

Recorded 2026-11-17. Step 4.2 is not frozen; Step 4.3 has not begun.

## Runtime and commands

### Follow-up verification

Python 3.11.9 is now available in .venv311. The original 382 tests passed on it
(1.90s). After adding 16 lexical review cases, **398 passed on Python 3.11.9 (1.81s)
and Python 3.15.2 (1.78s), with zero failures/skips**. Python 3.11 pip check passed.
No new interpreter or dependency was installed by the assistant during this follow-up.
See STEP_4_2_RUNTIME_RESOURCE_REVIEW.md and benchmarks/results/python311_guarded.json
for resource measurements and the remaining large-input concerns.

### Initial implementation evidence (historical)

Actual test runtime: Python 3.15.2, Windows, project-local .venv, Lark 1.3.1,
pytest 9.0.2, setuptools 80.9.0. No new dependency pins or interpreter installs.
`py -0p` lists only Python 3.15. The bundled document runtime is Python 3.12.14,
used only for historical PDF extraction/rendering, not claimed as a parser test run.
**At initial delivery, Python 3.11 runtime compatibility was unverified.** A newer runtime
test or a Python 3.11 syntax-only check is not substituted for that evidence.

| Check | Actual result |
|---|---|
| `.venv\Scripts\python.exe -m pytest -q` | **382 passed in 1.94s; 0 failures, 0 skips** |
| `.venv\Scripts\python.exe -m pip check` | No broken requirements found |
| Production runs of historical source cases | 21/21 expected syntax outcomes |
| Historical prototype wrapper | Original 21-case mismatch list empty; source unchanged |
| Noneditable wheel build/install | Passed; approved grammar package-data addition only |
| Installed-wheel parse outside checkout with isolated Python mode | Passed; import resolved inside packaging venv site-packages, .lark resource present |
| Frozen hash comparison | 12 protected files unchanged, table below |
| Frozen Step 4.1 architecture/AST/verification docs | Equal to prior review ZIP copies |

Build verification used `pip wheel --no-build-isolation --no-deps --wheel-dir
.review-build .`, installed the wheel and approved Lark dependency into
.review-build/venv, and executed its Python with `-I` from the separate visualization
workspace. No source-path injection or editable package was used for that smoke test.
The input was `Desktop "Installed" { CPU Main { TDP: 120 W } }`; the measured AST
unit and resource existence were asserted. Build execution used approval escalation
because this sandbox's brace-containing temp path previously broke setuptools.

## Test counts and provenance

The table below records the original 382 items. The follow-up adds
tests/lexer/test_review_edges.py (16 items), for a current total of 398. The 28
frozen Step 4.1 items and historical prototype are unchanged.

| Module | Collected/passed items |
|---|---:|
| tests/lexer/test_boundaries.py | 17 |
| tests/lexer/test_literals.py | 42 |
| tests/lexer/test_tokens.py | 197 |
| tests/parser/test_ast_mapping.py | 4 |
| tests/parser/test_conformance.py | 50 |
| tests/parser/test_diagnostics.py | 13 |
| tests/parser/test_expressions.py | 29 |
| tests/parser/test_packaging.py | 2 |
| Existing tests/test_ast.py | 16 |
| Existing tests/test_project.py | 12 |
| **Total** | **382** |

354 items are new Step 4.2 tests; 28 are the unchanged Step 4.1 items. Of the 354,
21 feed the unchanged historical source strings directly to the new parser. The
existing 28 still include one wrapper running the old 21-case probe. These are
not 403 independent pytest items and do not constitute complete grammar-equivalence proof.

Coverage includes every structural production, dynamic categories, all reserved
spellings across identifier contexts, literal decoding, signs/units/property boundaries,
recursive arrays/objects, options/bundles, references/rulesets, precedence/chains,
multiple Constraints blocks, exact spans and syntax/semantic separation. Parameterized
bounded nesting reaches 30 array levels. Ambiguity rejection is exercised with a
deliberately ambiguous test parser; production corpus produced no unexplained ambiguity.
Integer resource-limit errors remain distinct from syntax failures.

The initial run had 377 passes and two failing test expectations, both corrected:
`Config Main {}` is legal configuration syntax rather than an illegal category use;
an expected token offset was 27 but the correct original-character offset is 24.
Three additional diagnostics regressions cover later-lookahead error ordering,
early spaced-value-sign errors and explicit ambiguity reporting. Final failures: zero.

## Migration evidence

tests/fixtures/migrated/titan_workstation_pro.dsl is based on pages 7-9 of the original
Language Interface PDF. Extraction and rendered pages were reviewed using bundled
pypdf/pypdfium2 without installing packages. PROVENANCE.md records the differences.
The migration preserves six named options and the original constraint messages,
introduces approved inline option structures and explicit units, and is syntax-tested.
It is not a catalog-backed, completed or compatibility-validated computer build.

## Frozen integrity

SHA-256 values below matched before and after implementation. Generated Python bytecode
is excluded from frozen comparisons. No approved source PDF, grammar production,
AST dataclass, source-position contract, baseline test or prototype was altered.

| Protected file | SHA-256 |
|---|---|
| grammar/phase3.cfg | 3be963ff438a4834a8d2e8bf7db253e90dadc0d7f167cc91dd95b826e6e7fbda |
| grammar/phase3.ebnf | 385991422e1c2ca8f8e15ffa2bf88081447bc0d07a3bb375acdf07816def4484 |
| references/DSL_Domain_Modeling.pdf | 139b02cbfb2284a422a8c43675713fc3b739fbbce7de52e97f101a14e0ab818e |
| references/Language Interface.pdf | ef30d8bfdfc69d81a996b9d315491db976f4d0182f4dad50e1776ed96d3b5693 |
| src/hardware_dsl/ast/nodes.py | 831bd3707c6bfc8bfa87043adb92fc31d04f6bc38600a8f735d60dad51d4c561 |
| src/hardware_dsl/ast/__init__.py | 62205e9e21cc5ecf0cdee19b5aea8baf9e6f99b500971b47067078e78e9ae6e9 |
| src/hardware_dsl/source.py | 187353f7ebfc00817e133f1043efaf65c21bb88c835d81c680c0891fd927efa7 |
| prototype/step36_grammar_probe.py | 74d8d21ce541b87abc6ddb05ae943960843f8690ccbe857201a2fc33915f9e8e |
| tests/test_ast.py | 46dd5f5d53a22b89d6f167686d445dfdfcdce67c338784d1e343112890db51bd |
| tests/test_project.py | 99ba7eea3579c8a4469bf18feec8eb11cd5f36c543d35d70612c79855266197d |
| docs/PHASE3_LANGUAGE_INTERFACE.md | e6180552a8cd5c43e165262cd3054e4e83aab0d3f4de05c997b6ef358d8d75ba |
| docs/STEP_3_6_VERIFICATION.md | ff57c88474fad439d6d6424814973118c68f30bc4af6b9cbbb0dcfe2674f54a3 |

The sole approved packaging-contract adjustment is the .lark package-data stanza in
pyproject.toml; existing dependency pins and package metadata are unchanged. Prior
working-tree modifications were left in place; no commit was created.

## Remaining limits and review gate

- Python 3.11.9 runtime verification now passes; other 3.11 patch versions were not tested.
- No full ambiguity/equivalence proof, LALR conflict analysis, exhaustive fuzzing or
  approved production performance budget has been completed. Bounded resource probes
  now exist and expose large-input memory concerns; see the follow-up report.
- Operational recursion/integer limits remain interpreter-dependent; no hidden syntax
  restriction, global-limit mutation or automatic ambiguity resolution is introduced.
- No static type checker/linter was installed or run. Source retains a compact dynamic
  tree dispatcher, which reviewers should inspect when future grammar changes are proposed.
- V4 evaluation/conjunction, schema/unit validation, name resolution, materialization,
  completion profiles and all Step 4.3 work are intentionally absent.

Created production modules: lexer/tokens.py, boundaries.py, literals.py;
parser/api.py, diagnostics.py, locations.py, transformer.py and phase3.lark.
Modified parser/lexer initializers; added package-data metadata. Added tests/conftest.py,
three lexer modules, five parser modules, migrated fixture/provenance, implementation
and verification documentation. Updated AGENTS.md, README.md and PHASE4_PROPOSAL.md
status/usage. Earlier frozen specifications/design records were not rewritten.

Review archive: step_4_2_review.zip, containing source, tests/fixtures, reviewed documents,
metadata, unchanged grammar/prototype and original PDFs, plus SHA-256 manifest. It
excludes environments, Git metadata, caches, bytecode, build outputs, previous ZIPs,
temporary page renders and private configuration. Archive integrity and payload hashes
are checked after creation. Local .review-build and tmp/pdfs are verification artifacts,
not production source or review payloads.

Request independent review and owner approval before freezing Step 4.2. Do not begin
Step 4.3. Successful syntax tests alone do not authorize either action.
# Bounded-execution follow-up evidence

The resource-policy enforcement extension has its own report in
`STEP_4_2_BOUNDED_EXECUTION_VERIFICATION.md`. It adds execution tests without
changing the original 398 tests, the 21-case prototype or the frozen-file hashes
recorded below. Earlier test totals in this document describe their original runs.
The complete current evidence is in the follow-up report; Step 4.2 is not frozen.

