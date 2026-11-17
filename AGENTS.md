# Computer Hardware DSL — Instructions for Codex

## Authority and process
- `docs/PHASE3_LANGUAGE_INTERFACE.md` is the APPROVED, FROZEN Phase 3 baseline.
- `grammar/phase3.ebnf` and `grammar/phase3.cfg` are the authoritative companion grammar texts.
- `docs/STEP_3_6_VERIFICATION.md` documents the approved verification conclusions and limitations.
- `references/Language Interface.pdf` and `references/DSL_Domain_Modeling.pdf` are historical source documents. Preserve their vocabulary and distinguish original examples from the newer approved grammar.
- Follow **Design -> Document -> Verify -> Approve -> Freeze** for every step.
- Do not silently change approved rules. Explain any required revision and request human approval before altering a frozen baseline.
- Phase 4 implementation has NOT been approved; propose and review a plan before writing production code.

## Implementation direction (proposed, not frozen)
- Python 3.11+; Lark for lexer/parser prototype; pytest for production tests.
- Build the lexer/parser and AST before connecting MongoDB.
- Prototype local catalogs through JSON with a repository interface; MongoDB later.
- Keep parsing, name resolution, type/unit validation, configuration materialization, and constraint evaluation separate.
- Registered categories and unit types are data; never hardcode all hardware categories as lexer keywords.

## Safety and repo boundaries
- Read relevant specs before acting.
- Inspect changes and run tests after modifications. Report results and limitations.
- Do not modify historical source PDFs or the frozen specs without explicit approval.
- Do not install new dependencies, access unrelated personal files, or run destructive commands without requesting approval.
- Never commit credentials, secrets, or private configuration files.
- Ask for review of diffs before a commit or any consequential file change.
