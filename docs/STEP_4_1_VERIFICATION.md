# Step 4.1 — Verification and review

Status: IMPLEMENTED AND TESTED, AWAITING HUMAN REVIEW/APPROVAL; NOT FROZEN.
Recorded: 2026-11-17. Step 4.2 has not begun.

## Environment and results

Windows PowerShell, Python 3.15.2, project-local `.venv`, editable package installation.
The user approved creating the environment and installing dependencies. No global
packages were installed. Direct dependency versions are pinned in requirements-dev.txt
and pyproject.toml. The environment used:

```text
computer-hardware-dsl==0.1.0
setuptools==80.9.0
pytest==9.0.2
lark==1.3.1
colorama==0.4.6
iniconfig==2.3.1
packaging==26.3
pluggy==1.7.0
Pygments==2.21.0
pip==26.2.2
```

| Check | Result |
|---|---|
| Editable package installation, no dependency resolution | Successful |
| `.venv\Scripts\python.exe -m pytest -q` | **28 passed in 0.37s** |
| Historical prototype via pytest/runpy | **21 cases; 21 matched; 0 mismatched** |
| `.venv\Scripts\python.exe -m pip check` | No broken requirements found |
| Frozen documentation, grammars, PDFs and probe hashes | All seven files unchanged |
| `git diff --check` | Passed after removing a trailing-whitespace issue in the updated planning document |

The prototype is one of the 28 pytest tests, not 21 additional production tests.
Its mismatch list is asserted because the historical script does not return a failing
process status on mismatch. The script itself has not been edited.

The first editable-install attempt failed because setuptools interpreted braces in
the sandbox temporary path as substitution variables. The initial test collection
then failed because the package was not installed. Installation outside that sandbox,
after approval, succeeded; the full test run above then passed. Dependency download
also required approved network escalation after sandbox DNS failure.

## Coverage and code review

- Dataclasses are frozen/slotted with required spans; recursive annotations resolve.
- Source positions reject invalid coordinates and reversed ranges; empty spans work.
- Exact Decimal values, original numeric spellings, unresolved units are retained.
- Ordered duplicate properties and object entries remain available for diagnostics.
- New categories, semantically invalid zero quantities and empty constructs are representable.
- Catalog, bundle and inline option shapes retain metadata without resolving it.
- Nested objects/arrays, quoted keys, expressions and source-order declarations are retained.
- Multiple constraint blocks and forward ruleset applications remain distinct.
- All requested package boundaries import from the installed src layout.
- Direct dependency pins agree between project metadata and requirements-dev.txt.

Review found no AST dependency on Lark, catalog I/O or registry data. There are no
hardcoded hardware category keywords. Parser/evaluator/CLI packages contain only
scope docstrings, not partial implementations. Only source-location structural
invariants are checked at construction; domain validation remains outside the AST.

## Limitations

- Python 3.11 is the declared minimum, but only Python 3.15.2 was available for runtime tests.
- No static type checker or linter was installed/run. Type annotations are construction
  contracts, not runtime enforcement; callers must supply tuples and declared children.
- No production parser, lexer, semantic validator, repository, materializer, constraint
  evaluator or CLI exists. V1/V2 enforcement and V4 evaluation remain unimplemented.
- V3 workstation migration is still outstanding. No fully validated workstation fixture exists.
- Prototype success is representative syntax evidence, not grammar equivalence,
  conflict-freedom, semantic correctness or production readiness.
- Direct dependency pins and the environment record support reproduction, but no
  transitive cross-platform lockfile or multi-version CI matrix exists yet.

See STEP_4_1_ARCHITECTURE.md for unresolved decisions and later acceptance criteria.

## Change inventory and approval checklist

Created: pyproject.toml; hardware_dsl package with ast/nodes.py, source.py and the
requested package initializers; tests/test_ast.py and tests/test_project.py;
STEP_4_1_ARCHITECTURE.md, STEP_4_1_AST.md and this verification report.

Modified: AGENTS.md and PHASE4_PROPOSAL.md authorization status; README.md setup and
project guide; requirements-dev.txt development pins. The local ignored .venv was
created. Existing .gitkeep placeholders were retained. No commit was created.

Before freezing, review the new files as well as `git diff` (untracked files do not
appear in a normal diff). Confirm AST contracts, stage boundaries, test evidence,
known limitations and outstanding decisions. Explicit human approval is required to
freeze Step 4.1; proceeding to Step 4.2 additionally requires explicit authorization.
