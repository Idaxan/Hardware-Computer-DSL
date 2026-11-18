# Step 4.8 design

**Status: IMPLEMENTED AND APPROVED for delivered scope. See STEP_4_8_APPROVAL_RECORD.md.**

Add a standard-library argparse CLI through `python -m hardware_dsl` and the
`hardware-dsl` console entry point. No new dependencies, grammar changes or domain
logic. Preserve the existing modules and compose their public APIs.

- `parse FILE`: syntax checking; text summary or JSON AST with node types/spans.
- `validate FILE --catalog JSON --types PROFILE --computer NAME`: resolve all source
  declarations, type-check, materialize the selected computer, evaluate requirements.
- Mongo alternative: `--mongo-revision ID`, with URI read from a named environment
  variable (default HARDWARE_DSL_MONGO_URI), explicit database/collection defaults
  hardware_dsl/catalog_snapshots. Never write/import through the CLI.
- `--selections FILE`: JSON mapping group names to option-name arrays; reject duplicate
  keys, non-JSON numbers and malformed shapes. Default is no selections.
- `--mode draft|complete` defaults draft. Optional `--completion-profiles FILE` and
  `--profile NAME` must occur together. Complete mode cannot pass without a satisfied
  matching profile. Report draft status even when all requirements pass.
- `--format text|json`; JSON report_version 1, exact decimals encoded as
  {"decimal": "..."}, syntax node types and half-open source spans preserved.
- Exit 0: requested scope passed; 1: syntax/resolution/type/configuration/constraint
  failure; 2: usage, input file/profile/catalog, infrastructure or tool failure.
  Reports go to stdout; argparse usage errors go to stderr. False requirements remain
  separate from runtime errors and include the require/else message and location.
- Default parser uses the existing bounded Windows service on Windows; portable
  in-process elsewhere. `--parser` explicitly selects either. Never silently fall
  back after bounded execution failure. Bounded source reads enforce 128 KiB before
  decoding. Semantic validation still has no whole-pipeline memory/time guarantee.

New modules: cli/main.py (orchestration), cli/reporting.py (serialization/display),
__main__.py (module invocation). Narrow packaging change registers the console script.
No changes to prior parser, AST, semantic, repository or execution modules.

Acceptance: subprocess/module invocation; parse success/error/span/decimal output;
starter draft and illustrative complete mode; missing/mismatched profiles; valid and
invalid selections; name/type/false-constraint/runtime failures; JSON/catalog input
failures; bounded policy; installed command; read-only Mongo starter validation.
Use focused integration tests on Python 3.11 and newer, then an affected regression
run. No new benchmark campaign or unrelated deployment matrix. Stop after Step 4.8;
conditional approval applies only after necessary checks pass, with no separate freeze.
