# Computer Hardware DSL — Instructions for Codex

## Authority and process
- `docs/PHASE3_LANGUAGE_INTERFACE.md` is the APPROVED, FROZEN Phase 3 baseline.
- `grammar/phase3.ebnf` and `grammar/phase3.cfg` are the authoritative companion grammar texts.
- `docs/STEP_3_6_VERIFICATION.md` documents the approved verification conclusions and limitations.
- `references/Language Interface.pdf` and `references/DSL_Domain_Modeling.pdf` are historical source documents. Preserve their vocabulary and distinguish original examples from the newer approved grammar.
- Follow **Design -> Document -> Verify -> Approve -> Freeze** for every step.
- Do not silently change approved rules. Explain any required revision and request human approval before altering a frozen baseline.
- Step 4.1: APPROVED AND FROZEN. See `docs/STEP_4_1_APPROVAL_RECORD.md`; preserve its implementation and architectural contracts.
- Step 4.2: COMPLETE AND APPROVED. See `docs/STEP_4_2_APPROVAL_RECORD.md` for the owner-approved scope, evidence and limitations. A separate freeze action was not requested.
- Step 4.3: COMPLETE AND APPROVED under the owner's conditional authorization; necessary checks passed. See `docs/STEP_4_3_APPROVAL_RECORD.md`. No separate freeze action was requested.
- Step 4.4: COMPLETE AND APPROVED under the owner's conditional authorization; necessary checks passed. See `docs/STEP_4_4_APPROVAL_RECORD.md`. No separate freeze action was requested.
- Step 4.5: COMPLETE AND APPROVED under the owner's conditional authorization; necessary checks passed. See `docs/STEP_4_5_APPROVAL_RECORD.md`. No separate freeze action was requested.
- Step 4.6: COMPLETE AND APPROVED under the owner's conditional authorization; necessary checks passed. See `docs/STEP_4_6_APPROVAL_RECORD.md`. No separate freeze action was requested.
- Step 4.7: COMPLETE AND APPROVED under the owner's conditional authorization; local and live MongoDB checks passed. See `docs/STEP_4_7_APPROVAL_RECORD.md`. No separate freeze action was requested.
- Step 4.8: COMPLETE AND APPROVED under the owner's conditional authorization; necessary checks passed. See `docs/STEP_4_8_APPROVAL_RECORD.md`. No separate freeze action was requested.
- Phase 4's implementation sequence is complete for its documented scope. Stop here; further steps and separate freeze actions require explicit approval.

- Step 4.2 resource policy: APPROVED; bounded-execution IMPLEMENTATION AUTHORIZED. See `docs/STEP_4_2_RESOURCE_POLICY.md`. The owner approved `docs/STEP_4_2_BOUNDED_EXECUTION_DESIGN.md`, including its transport and aggregate job limits, and authorized implementation. This does not freeze Step 4.2.

## Selected technology direction (Step 4.1 approved and frozen)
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
