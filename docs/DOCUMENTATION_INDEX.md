# Documentation index

**Consolidated reference — 2026-11-18 (America/Managua).**

The Python DSL engine and CLI are implemented. Phase 4 is complete and approved for
its documented scope. IDE Step 1's local parsing HTTP service is approved; Step 2
validation and Step 3 catalog browsing are approved. Step 4 visual viewing is approved. Step 5 initial new-document authoring/export is approved. Step 6 integration hardening is approved. Step 7 editable project save/open is implemented for review; an LSP service and full imported-source editing are not implemented. This index
organizes the actual project documents, not the full chat transcript.

Current IDE status (2026-11-21): Steps 1–12 approved; Step 13 local usability/release
candidate implemented for review. Earlier status text above describes historical milestones.

- [Current IDE user guide](IDE_USER_GUIDE.md): startup and all implemented workflows.
- [40-product catalog guide](DESKTOP_CATALOG_V2_GUIDE.md): five products per category, only JSON/Mongo active, replacing components, validating and publishing; [verification](DESKTOP_CATALOG_V2_VERIFICATION.md).
- [Complete desktop walkthrough](COMPLETE_DESKTOP_WALKTHROUGH.md): beginner steps for three RAM choices, 15 rules, Complete-mode validation and confirmed website publication.
- [Real desktop completeness](REAL_DESKTOP_COMPLETENESS.md): curated complete-mode example, CPU cooler, strict facts and 15 compatibility rules; awaiting review.
- [Catalog expansion v2 and finishing priorities](CATALOG_EXPANSION_V2.md): 24-product revision, grammar locations, and proposed release milestones.
- [Confirmed IDE publication](IDE_PUBLISH_BUTTON.md): validate, confirm and publish a computer version without PowerShell requests.
- [Beginner desktop walkthrough](DESKTOP_THREE_OPTIONS_WALKTHROUGH.md): three hardware options, explicit rules, validation, and local website publication.
- [Inline validation and compact catalog editing](IDE_VALIDATION_FEEDBACK.md): implementation, evidence, and visual acceptance limitations.
- [Mongo connection fix and troubleshooting](MONGO_CONNECTION_FIX.md): local defaults, read-only checks, diagnostics and verification.
- [Step 13 design](IDE_STEP_13_DESIGN.md), [implementation](IDE_STEP_13_IMPLEMENTATION.md), [verification and open acceptance checks](IDE_STEP_13_VERIFICATION.md).

- [Step 12 design](IDE_STEP_12_DESIGN.md), [usage and implementation](IDE_STEP_12_IMPLEMENTATION.md), [verification](IDE_STEP_12_VERIFICATION.md).

- [Step 11 design](IDE_STEP_11_DESIGN.md), [usage and implementation](IDE_STEP_11_IMPLEMENTATION.md), [verification](IDE_STEP_11_VERIFICATION.md).

- [Step 10 design](IDE_STEP_10_DESIGN.md), [usage and implementation](IDE_STEP_10_IMPLEMENTATION.md), [verification](IDE_STEP_10_VERIFICATION.md).

- [Step 9 design](IDE_STEP_9_DESIGN.md), [usage and implementation](IDE_STEP_9_IMPLEMENTATION.md), [verification](IDE_STEP_9_VERIFICATION.md).
- [Real hardware catalog and manufacturer source index](../data/real_hardware/README.md).

## Start here

- [User guide](USER_GUIDE.md): setup, terminal use, MongoDB, results and limits.
- [Implementation guide](IMPLEMENTATION_GUIDE.md): modules, Python APIs and extension boundaries.
- [Visual IDE direction](VISUAL_IDE_INTEGRATION.md): roadmap; see Step 4 for the current implementation.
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

IDE work is separate from the completed Phase 4 baseline:

- [IDE Step 1 design](IDE_STEP_1_DESIGN.md)
- [IDE Step 1 run instructions](IDE_STEP_1_IMPLEMENTATION.md)
- [IDE Step 1 verification](IDE_STEP_1_VERIFICATION.md)
- [IDE Step 1 approval](IDE_STEP_1_APPROVAL_RECORD.md)
- [IDE Step 2 design](IDE_STEP_2_DESIGN.md)
- [IDE Step 2 walkthrough](IDE_STEP_2_IMPLEMENTATION.md)
- [IDE Step 2 verification](IDE_STEP_2_VERIFICATION.md)
- [IDE Step 2 approval](IDE_STEP_2_APPROVAL_RECORD.md)
- [IDE Step 3 design](IDE_STEP_3_DESIGN.md)
- [IDE Step 3 walkthrough](IDE_STEP_3_IMPLEMENTATION.md)
- [IDE Step 3 verification](IDE_STEP_3_VERIFICATION.md)
- [IDE Step 3 approval](IDE_STEP_3_APPROVAL_RECORD.md)
- [IDE Step 4 design](IDE_STEP_4_DESIGN.md)
- [IDE Step 4 browser walkthrough](IDE_STEP_4_IMPLEMENTATION.md)
- [IDE Step 4 verification](IDE_STEP_4_VERIFICATION.md)
- [IDE Step 4 approval](IDE_STEP_4_APPROVAL_RECORD.md)
- [IDE Step 5 design](IDE_STEP_5_DESIGN.md)
- [IDE Step 5 authoring walkthrough](IDE_STEP_5_IMPLEMENTATION.md)
- [IDE Step 5 verification](IDE_STEP_5_VERIFICATION.md)
- [IDE Step 5 approval](IDE_STEP_5_APPROVAL_RECORD.md)
- [IDE Step 6 design](IDE_STEP_6_DESIGN.md)
- [IDE Step 6 changes and usage](IDE_STEP_6_IMPLEMENTATION.md)
- [IDE Step 6 verification](IDE_STEP_6_VERIFICATION.md)
- [IDE Step 6 approval](IDE_STEP_6_APPROVAL_RECORD.md)
- [IDE Step 7 design](IDE_STEP_7_DESIGN.md)
- [IDE Step 7 save/open walkthrough](IDE_STEP_7_IMPLEMENTATION.md)
- [IDE Step 7 verification](IDE_STEP_7_VERIFICATION.md)
- [IDE Step 7 approval](IDE_STEP_7_APPROVAL_RECORD.md)
- [IDE Step 8 catalog picker design](IDE_STEP_8_DESIGN.md)
- [IDE Step 8 usage](IDE_STEP_8_IMPLEMENTATION.md)
- [IDE Step 8 verification](IDE_STEP_8_VERIFICATION.md)

Phase 4 checkpoint: local Git commit `65a3c85`; no push. IDE changes remain uncommitted.
Step 7 is approved; its historical review package is `ide_step_7_review.zip`. Step 8 catalog picker is implemented for review; current package is `ide_step_8_review.zip`.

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

## Step 14 GUI redesign — 2026-11-21

Implemented, awaiting owner review: [design](IDE_STEP_14_DESIGN.md),
[changes and usage](IDE_STEP_14_IMPLEMENTATION.md), and
[verification](IDE_STEP_14_VERIFICATION.md). Step 13 browser/live-mirror checks
remain open. Step 15 drag and drop has not started.

Step 14 refinement separates Computer Builder, Catalog Manager and Validation
into hash-routed views; see the current Step 14 walkthrough. Restart the backend
for the new navigation asset route. No Step 15 work is included.

## Step 15 — catalog drag and drop

Implemented, awaiting review: [design](IDE_STEP_15_DESIGN.md),
[usage and changes](IDE_STEP_15_IMPLEMENTATION.md),
[verification](IDE_STEP_15_VERIFICATION.md). Drag a product card directly to fixed hardware or an option bundle. Earlier statements that Step 15 has
not started are historical; native browser acceptance is still pending.

## Published versions and website API

The [API guide](PUBLISHED_MODELS_API.md) describes immutable model publication,
explicit-version loading and selection validation. See [design](PUBLISHED_MODELS_DESIGN.md)
and [test evidence](PUBLISHED_MODELS_VERIFICATION.md). Publishing currently uses
the API, not an IDE button. The saved demo is synthetic. No website deployment
or commerce integration has been performed.

Current UI refinement: [sidebar, compact dialogs and verification](IDE_SIDEBAR_DIALOG_REFINEMENT.md).

[Jastax website integration and startup](WEBSITE_INTEGRATION.md) — separate React/Vite checkout connected to the published-model API (local development).

[Complete website models guide](WEBSITE_MODELS_USER_GUIDE.md): startup, publishing custom models, switching versions, endpoint map, troubleshooting and deployment boundaries.
