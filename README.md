# Computer Hardware DSL

Start with the [complete documentation index](docs/DOCUMENTATION_INDEX.md),
[user guide](docs/USER_GUIDE.md), [implementation guide](docs/IMPLEMENTATION_GUIDE.md)
and [proposed visual IDE integration](docs/VISUAL_IDE_INTEGRATION.md).

Phase 2, Phase 3 and Step 4.1 are approved and frozen. **Step 4.2 is COMPLETE AND APPROVED.**
See [the approval record](docs/STEP_4_2_APPROVAL_RECORD.md) for scope and accepted limitations. The project contains an installable AST
foundation and source-to-AST parser. Step 4.3 catalog and name resolution is also
**COMPLETE AND APPROVED**; see [implementation and usage](docs/STEP_4_3_IMPLEMENTATION.md)
and [approval record](docs/STEP_4_3_APPROVAL_RECORD.md). Step 4.4 semantic type/unit validation is also **COMPLETE AND APPROVED**; see
[usage and boundaries](docs/STEP_4_4_IMPLEMENTATION.md). Step 4.5 configuration materialization is also **COMPLETE AND APPROVED**; see
[configuration usage and limits](docs/STEP_4_5_IMPLEMENTATION.md). Step 4.6 constraint evaluation is also **COMPLETE AND APPROVED**; see
[constraint usage and limits](docs/STEP_4_6_IMPLEMENTATION.md). Step 4.7's MongoDB
snapshot adapter is **COMPLETE AND APPROVED**, with local and live persistence checks
passing. See [MongoDB setup and usage](docs/STEP_4_7_IMPLEMENTATION.md).
Step 4.8's CLI is **COMPLETE AND APPROVED**; see
[commands, output and limits](docs/STEP_4_8_IMPLEMENTATION.md). The Phase 4 implementation
sequence is complete for its documented scope, without a separate freeze action.

Run a local draft validation from the project root:

```powershell
.venv311/Scripts/python.exe -m hardware_dsl validate data/starter/desktop.dsl --catalog data/starter/catalog.json --types data/starter/types.json --computer Starter
```

Use `parse FILE --format json` to inspect the AST and `validate --help` for catalog,
selection and completion-profile options. Draft success does not establish completeness.

A [local starter catalog](data/starter/README.md) now supplies 27 synthetic products
across nine hardware categories, a matching type/unit profile and an example desktop.
It is available in MongoDB as revision `starter-samples-v1`.

See [Step 4.2 implementation](docs/STEP_4_2_IMPLEMENTATION.md) for parser usage and
[verification](docs/STEP_4_2_VERIFICATION.md) for tests, provenance and limitations.

An opt-in Windows bounded service is also implemented and approved. Use `from hardware_dsl.execution import parse_program_bounded` with the same
`text` and keyword-only `source_id` arguments. It enforces the approved local input
profile in a separate job with a 512 MiB committed-memory cap and a 10-second
cancellation deadline. The existing in-process parser remains unchanged.
See [bounded execution](docs/STEP_4_2_BOUNDED_EXECUTION_IMPLEMENTATION.md) and
[its verification](docs/STEP_4_2_BOUNDED_EXECUTION_VERIFICATION.md) for usage and limits.

## Development setup (Windows PowerShell)

Use Python 3.11+. From the project root:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe prototype\step36_grammar_probe.py
```

If the launcher is unavailable, replace `py -3` with the full path to Python.
Using the venv executable avoids activation-policy changes. Installation needs network
access. Agents must ask before installing additional dependencies. On macOS/Linux,
use `python3 -m venv .venv` and `.venv/bin/python` for subsequent commands.

Direct dependencies are pinned: Lark 1.3.1, pytest 9.0.2, setuptools 80.9.0.
This is not a cross-platform transitive lockfile. See the verification report for the
exact tested environment. Tests use the installed package without sys.path patches.

```python
from hardware_dsl.ast.nodes import Program
from hardware_dsl.source import SourcePosition, SourceSpan

origin = SourcePosition(offset=0, line=1, column=1)
program = Program(span=SourceSpan(source_id="empty.dsl", start=origin, end=origin))
```

## Project guide

| Path | Purpose |
|---|---|
| `src/hardware_dsl/ast/nodes.py` | Syntax dataclasses |
| `src/hardware_dsl/source.py` | Positions and spans |
| `src/hardware_dsl/execution/` | Optional Windows bounded parser service |
| Other `src/hardware_dsl/` packages | Catalogs, resolution, typing, materialization, constraints and CLI |
| `tests/` | AST, syntax, semantic, repository, configuration, execution and CLI tests |
| `prototype/step36_grammar_probe.py` | Unchanged 21-case syntax-only probe |
| `docs/STEP_4_1_ARCHITECTURE.md` | Architecture and outstanding decisions |
| `docs/STEP_4_1_AST.md` | Class contracts and example |
| `docs/STEP_4_1_VERIFICATION.md` | Test results, limits and review checklist |
| `docs/PHASE4_PROPOSAL.md` | Updated authorization and later gates |
| `docs/PHASE3_LANGUAGE_INTERFACE.md` | Frozen language baseline |
| `docs/STEP_3_6_VERIFICATION.md` | Frozen V1-V4 decisions |
| `grammar/phase3.ebnf`, `grammar/phase3.cfg` | Both authoritative grammar companions |
| `references/*.pdf` | Unmodified historical sources |

The probe's expected summary is `TOTAL: 21 cases; 21 matched; 0 mismatched`.
That does not establish production parsing or semantic correctness. Review changes
before committing. Steps 4.2-4.8 are complete and approved, without separate freeze actions. Further work requires explicit authorization.
