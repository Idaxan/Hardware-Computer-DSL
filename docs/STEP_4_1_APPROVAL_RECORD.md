# Computer Hardware DSL — Step 4.1 Approval and Freeze Record

**Version:** 1.0  
**Decision:** APPROVED AND FROZEN by project owner  
**Date:** 2026-11-17  
**Step:** 4.1 — Project Architecture and AST Design  
**Next authorization:** Step 4.2 **design and documentation only**. Production lexer/parser implementation is **not authorized**.

## Approved scope

The Step 4.1 Python project architecture and AST foundation are accepted, based on the user-provided `step_4_1_review.zip` and the independent reviewer report `STEP_4_1_INDEPENDENT_REVIEW.md`.

- `src/hardware_dsl` package with clearly separated parser, lexer, AST, domain, catalog, validation, configuration, constraints, and CLI namespaces.
- `src/hardware_dsl/ast/nodes.py`: immutable, source-oriented AST dataclasses representing the frozen Phase 3 syntax; no name resolution or hardware semantics in the AST.
- `src/hardware_dsl/source.py`: source positions and half-open character spans for diagnostics.
- `pyproject.toml`, development requirements, initial pytest tests, setup documentation, architectural decisions and limitations.
- The approved distinction between syntax declarations, catalog component models, and materialized component instances.

## Evidence reviewed

| Check | Result |
|---|---|
| Independent pytest run | 28/28 passed, Python 3.13.5 |
| ZIP SHA-256 manifest | 28/28 matched |
| Frozen EBNF and CFG compared with previous handoff | Byte-for-byte match |
| Frozen Phase 3 documents and historical 21-case probe compared | Byte-for-byte match |
| All 15 packaged Python files parsed using Python 3.11 syntax rules | Passed |
| Actual runtime tests under Python 3.11 | **Not verified** |
| Original source PDF hash comparison | **Not verified** from review ZIP; PDFs were not included |

The 28 pytest items include a **single wrapper test executing the historical 21-case grammar probe**; this is not 49 independent pytest tests. The probe is not the production parser.

## Accepted limitations / carry-forward items

- Python 3.11 runtime compatibility still requires execution using a real Python 3.11 interpreter.
- AST constructor annotations are not enforced at runtime for every field; parser correctness and optional structural validation are future concerns.
- Step 4.2 must enforce reserved keyword exclusions (V1), numeric-unit/property boundaries (V2), precise source spans, grammar precedence and chain-comparison rejection.
- Original workstation fixture migration (V3) and multiple-constraints semantics (V4) remain integration obligations; parsing is not full semantic evaluation.
- JSON catalog schema, repository resolution, semantic types, configuration materialization, constraint evaluation, CLI, and MongoDB adapter are future stages.

## Freeze and change control

Step 4.1 is **approved and frozen**. Maintain existing source code and frozen Phase 2/3 specifications as the baseline. Corrective changes to frozen contracts require explicit review and approval; routine nonbreaking documentation status updates may reference this record. Do not retroactively rewrite independent review findings as though Python 3.11 runtime was verified.

## Next gate

**Step 4.2 — Lexer and Parser:** the user authorizes **design only** (architecture decisions, reviewed mapping from EBNF/CFG to Lark, risk analysis, test plan, draft conformance fixtures and acceptance criteria). No production implementation, dependencies, or grammar changes until explicit Step 4.2 design approval.
