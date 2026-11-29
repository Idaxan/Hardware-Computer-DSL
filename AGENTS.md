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

- IDE Step 1: COMPLETE AND APPROVED by the owner. See `docs/IDE_STEP_1_APPROVAL_RECORD.md`. No separate freeze action.
- IDE Step 2: COMPLETE AND APPROVED. See `docs/IDE_STEP_2_APPROVAL_RECORD.md`. No separate freeze action.
- IDE Step 3: COMPLETE AND APPROVED. See `docs/IDE_STEP_3_APPROVAL_RECORD.md`. No separate freeze action.
- IDE Step 4: COMPLETE AND APPROVED. See `docs/IDE_STEP_4_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 5: COMPLETE AND APPROVED. See `docs/IDE_STEP_5_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 6: COMPLETE AND APPROVED. See `docs/IDE_STEP_6_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 7: COMPLETE AND APPROVED. See `docs/IDE_STEP_7_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 8: COMPLETE AND APPROVED for its documented scope and verification limitations. See `docs/IDE_STEP_8_APPROVAL_RECORD.md`. Stop before later steps; no commit or freeze authorized.
- IDE Step 9: COMPLETE AND APPROVED. See `docs/IDE_STEP_9_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 10: COMPLETE AND APPROVED. See `docs/IDE_STEP_10_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 11: COMPLETE AND APPROVED. See `docs/IDE_STEP_11_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 12: COMPLETE AND APPROVED. See `docs/IDE_STEP_12_APPROVAL_RECORD.md`. No separate freeze.
- IDE Step 13: local usability/release candidate IMPLEMENTED - AWAITING OWNER REVIEW. See `docs/IDE_STEP_13_IMPLEMENTATION.md` and `docs/IDE_STEP_13_VERIFICATION.md`. Browser/live-mirror acceptance items remain explicit; Step 14 is separately authorized. No commit or freeze authorized.
- IDE Step 14: GUI redesign with separate Builder/Catalog/Validation views IMPLEMENTED - AWAITING OWNER REVIEW. See `docs/IDE_STEP_14_IMPLEMENTATION.md` and `docs/IDE_STEP_14_VERIFICATION.md`. Step 15 separately authorized by the owner’s continue instruction; no commit or freeze authorized.
- IDE Step 15: catalog drag and drop IMPLEMENTED - AWAITING OWNER REVIEW. See `docs/IDE_STEP_15_IMPLEMENTATION.md` and `docs/IDE_STEP_15_VERIFICATION.md`. Stop before Step 16; no commit or freeze authorized.
- Published model repository/API: IMPLEMENTED - AWAITING OWNER REVIEW under explicit owner authorization. See `docs/PUBLISHED_MODELS_API.md` and `docs/PUBLISHED_MODELS_VERIFICATION.md`. JSON snapshots and a local demo publication are implemented; no public deployment, next milestone, commit or freeze authorized.
- Sidebar/dialog UI refinement: IMPLEMENTED - AWAITING OWNER REVIEW. See `docs/IDE_SIDEBAR_DIALOG_REFINEMENT.md`. No next milestone, commit or freeze authorized.
- Jastax website integration: IMPLEMENTED - AWAITING OWNER REVIEW. See `docs/WEBSITE_INTEGRATION.md`. Separate clone under integrations/; npm ci authorized for its locked dependencies. No commit, push, public deployment or next milestone authorized.
- Phase 4 is checkpointed in local Git commit `65a3c85`; no push was requested. IDE changes require separate diff review before a commit.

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
