# Documentation index

**Consolidated reference — 2026-11-18 (America/Managua).**

The Python DSL engine and CLI are implemented. Phase 4 is complete and approved for
its documented scope; no visual IDE or HTTP/LSP service is implemented. This index
organizes the actual project documents, not the full chat transcript.

## Start here

- [User guide](USER_GUIDE.md): setup, terminal use, MongoDB, results and limits.
- [Implementation guide](IMPLEMENTATION_GUIDE.md): modules, Python APIs and extension boundaries.
- [Visual IDE proposal](VISUAL_IDE_INTEGRATION.md): recommendation, transport and next steps. PROPOSED, not implemented.
- [Project README](../README.md): quick start.
- [Starter catalog](../data/starter/README.md): 27 fictional products and validation evidence.

## Authority and history

Phase 2/3 and Step 4.1 are approved/frozen. Steps 4.2-4.8 are complete/approved for
recorded scope, without separate freeze actions. Read each step's latest approval
record alongside design/implementation/verification. Historical "not yet authorized"
statements describe earlier status and are superseded by later approval records;
frozen documents are not silently rewritten.

- [Current instructions](../AGENTS.md)
- [Historical domain modeling PDF](../references/DSL_Domain_Modeling.pdf)
- [Historical language interface PDF](../references/Language%20Interface.pdf)
- [Approved Phase 3 baseline](PHASE3_LANGUAGE_INTERFACE.md)
- [Authoritative EBNF](../grammar/phase3.ebnf) and [CFG](../grammar/phase3.cfg)
- [V1-V4 verification](STEP_3_6_VERIFICATION.md)
- [Phase 4 sequence and closure](PHASE4_PROPOSAL.md)

## Complete Phase 4 record

### Step 4.1: Architecture and AST

- [Computer Hardware DSL — Step 4.1 Approval and Freeze Record](STEP_4_1_APPROVAL_RECORD.md) — `STEP_4_1_APPROVAL_RECORD.md`
- [Step 4.1 — Project architecture](STEP_4_1_ARCHITECTURE.md) — `STEP_4_1_ARCHITECTURE.md`
- [Step 4.1 — AST contracts](STEP_4_1_AST.md) — `STEP_4_1_AST.md`
- [Step 4.1 external architecture review](STEP_4_1_EXTERNAL_REVIEW.md) — `STEP_4_1_EXTERNAL_REVIEW.md`
- [Step 4.1 — Verification and review](STEP_4_1_VERIFICATION.md) — `STEP_4_1_VERIFICATION.md`

### Step 4.2: Lexer, parser and bounded execution

- [Step 4.2 approval record](STEP_4_2_APPROVAL_RECORD.md) — `STEP_4_2_APPROVAL_RECORD.md`
- [Step 4.2 - Bounded execution design](STEP_4_2_BOUNDED_EXECUTION_DESIGN.md) — `STEP_4_2_BOUNDED_EXECUTION_DESIGN.md`
- [**Current status: COMPLETE AND APPROVED.** See `STEP_4_2_APPROVAL_RECORD.md` (2026-11-18), which supersedes earlier awaiting-review text below. No separate freeze action is recorded.](STEP_4_2_BOUNDED_EXECUTION_IMPLEMENTATION.md) — `STEP_4_2_BOUNDED_EXECUTION_IMPLEMENTATION.md`
- [Step 4.2 - Bounded execution verification](STEP_4_2_BOUNDED_EXECUTION_VERIFICATION.md) — `STEP_4_2_BOUNDED_EXECUTION_VERIFICATION.md`
- [Computer Hardware DSL — Step 4.2 Lexer and Parser Design Brief](STEP_4_2_DESIGN_BRIEF.md) — `STEP_4_2_DESIGN_BRIEF.md`
- [Step 4.2 — Lexer and parser design proposal](STEP_4_2_DESIGN_PROPOSAL.md) — `STEP_4_2_DESIGN_PROPOSAL.md`
- [**Current status: COMPLETE AND APPROVED.** See `STEP_4_2_APPROVAL_RECORD.md` (2026-11-18), which supersedes earlier awaiting-review text below. No separate freeze action is recorded.](STEP_4_2_IMPLEMENTATION.md) — `STEP_4_2_IMPLEMENTATION.md`
- [Step 4.2 — Local input and resource policy](STEP_4_2_RESOURCE_POLICY.md) — `STEP_4_2_RESOURCE_POLICY.md`
- [Step 4.2 — Runtime, lexical and resource follow-up](STEP_4_2_RUNTIME_RESOURCE_REVIEW.md) — `STEP_4_2_RUNTIME_RESOURCE_REVIEW.md`
- [Step 4.2 — Lexer and parser test plan](STEP_4_2_TEST_PLAN.md) — `STEP_4_2_TEST_PLAN.md`
- [**Current status: COMPLETE AND APPROVED.** See `STEP_4_2_APPROVAL_RECORD.md` (2026-11-18), which supersedes earlier awaiting-review text below. No separate freeze action is recorded.](STEP_4_2_VERIFICATION.md) — `STEP_4_2_VERIFICATION.md`

### Step 4.3: Catalog and name resolution

- [Step 4.3 approval record](STEP_4_3_APPROVAL_RECORD.md) — `STEP_4_3_APPROVAL_RECORD.md`
- [Step 4.3 - Catalog and name resolution](STEP_4_3_DESIGN.md) — `STEP_4_3_DESIGN.md`
- [Step 4.3 - Catalog and name resolution](STEP_4_3_IMPLEMENTATION.md) — `STEP_4_3_IMPLEMENTATION.md`
- [Step 4.3 verification](STEP_4_3_VERIFICATION.md) — `STEP_4_3_VERIFICATION.md`

### Step 4.4: Types and units

- [Step 4.4 approval record](STEP_4_4_APPROVAL_RECORD.md) — `STEP_4_4_APPROVAL_RECORD.md`
- [Step 4.4 - Semantic types and units](STEP_4_4_DESIGN.md) — `STEP_4_4_DESIGN.md`
- [Step 4.4 - Semantic type and unit validation](STEP_4_4_IMPLEMENTATION.md) — `STEP_4_4_IMPLEMENTATION.md`
- [Step 4.4 verification](STEP_4_4_VERIFICATION.md) — `STEP_4_4_VERIFICATION.md`

### Step 4.5: Configurations and completion

- [Step 4.5 approval record](STEP_4_5_APPROVAL_RECORD.md) — `STEP_4_5_APPROVAL_RECORD.md`
- [Step 4.5 - Configuration engine](STEP_4_5_DESIGN.md) — `STEP_4_5_DESIGN.md`
- [Step 4.5 - Configuration engine](STEP_4_5_IMPLEMENTATION.md) — `STEP_4_5_IMPLEMENTATION.md`
- [Step 4.5 verification](STEP_4_5_VERIFICATION.md) — `STEP_4_5_VERIFICATION.md`

### Step 4.6: Constraint evaluation

- [Step 4.6 approval record](STEP_4_6_APPROVAL_RECORD.md) — `STEP_4_6_APPROVAL_RECORD.md`
- [Step 4.6 - Constraint evaluation](STEP_4_6_DESIGN.md) — `STEP_4_6_DESIGN.md`
- [Step 4.6 - Constraint evaluation](STEP_4_6_IMPLEMENTATION.md) — `STEP_4_6_IMPLEMENTATION.md`
- [Step 4.6 verification](STEP_4_6_VERIFICATION.md) — `STEP_4_6_VERIFICATION.md`

### Step 4.7: MongoDB repository

- [Step 4.7 approval record](STEP_4_7_APPROVAL_RECORD.md) — `STEP_4_7_APPROVAL_RECORD.md`
- [Step 4.7 design](STEP_4_7_DESIGN.md) — `STEP_4_7_DESIGN.md`
- [Step 4.7 MongoDB catalog snapshots](STEP_4_7_IMPLEMENTATION.md) — `STEP_4_7_IMPLEMENTATION.md`
- [Step 4.7 verification](STEP_4_7_VERIFICATION.md) — `STEP_4_7_VERIFICATION.md`

### Step 4.8: CLI and end-to-end validation

- [Step 4.8 approval record](STEP_4_8_APPROVAL_RECORD.md) — `STEP_4_8_APPROVAL_RECORD.md`
- [Step 4.8 design](STEP_4_8_DESIGN.md) — `STEP_4_8_DESIGN.md`
- [Step 4.8 local command-line interface](STEP_4_8_IMPLEMENTATION.md) — `STEP_4_8_IMPLEMENTATION.md`
- [Step 4.8 verification](STEP_4_8_VERIFICATION.md) — `STEP_4_8_VERIFICATION.md`

## Supporting examples and verification

- [Starter DSL](../data/starter/desktop.dsl), [catalog](../data/starter/catalog.json), [types](../data/starter/types.json).
- [Migrated workstation](../tests/fixtures/migrated/titan_workstation_pro.dsl) and [provenance](../tests/fixtures/migrated/PROVENANCE.md).
- [Illustrative completion profiles](../tests/fixtures/configuration/illustrative_completion_profiles.json).
- [Original 21-case prototype](../prototype/step36_grammar_probe.py): historical syntax reference.
- [Benchmark documentation](../benchmarks/README.md).
- [Packaging](../pyproject.toml), [development requirements](../requirements-dev.txt), [Mongo requirements](../requirements-mongo.txt).

Step 4.8 records 619 affected tests passed and one opt-in repository test skipped;
21 new CLI cases passed on Python 3.11.9 and 3.15.2. Separate live Mongo CLI and
installed-command checks passed. Earlier steps preserve their own evidence. Counts
overlap: do not sum them into an invented total or describe them as one full run.
Starter validation separately checked 27 products, nine instances and eight rules.

Limitations: fictional data, illustrative completion profiles, undeclared physical
compatibility rules, Windows-specific bounded parsing, no whole-pipeline hard resource
guarantee, snapshot-based Mongo storage, and no visual editing/source regeneration.

## Documentation package

`hardware_dsl_documentation.zip` in the project root contains all documentation,
historical PDFs/grammars, examples and reference implementation/tests. It builds on
the Step 4.8 review package and includes the consolidated guides. MANIFEST.sha256
records archived bytes. Virtual environments, Git metadata, database files, credentials,
caches and earlier ZIPs are excluded. Historical step ZIPs remain unchanged.

This update authorizes no new phase, dependency installation or freeze.

Documentation verification: 95 local links in the README/new guides resolved. The
implementation guide Python example ran on Python 3.11 and returned True with
profile_missing, as documented. No production code changed or broad test rerun was
needed for this documentation-only update.
