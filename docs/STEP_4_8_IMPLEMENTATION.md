# Step 4.8 local command-line interface

**Status: COMPLETE AND APPROVED for delivered scope. Not separately frozen.**

The CLI composes the approved parser, resolution, typing, configuration and constraint
APIs. It does not duplicate hardware rules or mutate catalogs. New source:
`hardware_dsl/__main__.py`, `cli/main.py`, `cli/reporting.py`. The only packaging change
registers `hardware-dsl = hardware_dsl.cli.main:main`. No new dependency is required.

## Run from the project root

The module command works with the existing editable project environment:

```powershell
.venv311/Scripts/python.exe -m hardware_dsl --help
.venv311/Scripts/python.exe -m hardware_dsl parse data/starter/desktop.dsl
.venv311/Scripts/python.exe -m hardware_dsl parse data/starter/desktop.dsl --format json
.venv311/Scripts/python.exe -m hardware_dsl validate data/starter/desktop.dsl --catalog data/starter/catalog.json --types data/starter/types.json --computer Starter
```

`parse --format json` includes the AST. Text mode summarizes the declaration count.
The validation example returns exit 0 with `mode: draft` and
`completion.status: profile_missing`; all eight declared constraints pass. It is not
a claim of physical computer completeness or vendor-certified compatibility.

The installed shortcut is equivalent:

```powershell
.venv311/Scripts/hardware-dsl.exe validate data/starter/desktop.dsl --catalog data/starter/catalog.json --types data/starter/types.json --computer Starter
```

To register it after obtaining a fresh checkout, install the project with the existing
development dependencies: `python -m pip install --no-deps --no-build-isolation -e .`.
Both project environments were refreshed. If a sandbox temporary directory containing
braces causes a setuptools `invalid variable` error, set TEMP and TMP to a writable
project-local build directory for that installation. No dependency upgrade is needed.

## Complete mode and configuration choices

```powershell
.venv311/Scripts/python.exe -m hardware_dsl validate data/starter/desktop.dsl --catalog data/starter/catalog.json --types data/starter/types.json --computer Starter --mode complete --completion-profiles tests/fixtures/configuration/illustrative_completion_profiles.json --profile illustrative-desktop
```

This checks the *illustrative* profile, not an authoritative vendor build definition.
Complete mode requires a matching satisfied profile; absent/mismatched/incomplete
profiles fail. Draft mode can report missing/incomplete completion while returning
success for the checks requested. No Server profile is invented or auto-selected.

For programs containing Config groups, supply `--selections choices.json`. Its format
is `{"GroupName": ["OptionOne", "OptionTwo"]}`. Keys and options are exact names.
Duplicates, unknown names, counts and bundle semantics are handled by the existing
configuration engine; malformed JSON shape/duplicate JSON keys fail before it runs.
The starter desktop has fixed components and needs no selections file.

## MongoDB (read-only)

```powershell
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://localhost:27017'
.venv311/Scripts/python.exe -m hardware_dsl validate data/starter/desktop.dsl --mongo-revision starter-samples-v1 --types data/starter/types.json --computer Starter
Remove-Item Env:HARDWARE_DSL_MONGO_URI
```

Mongo defaults: database hardware_dsl, collection catalog_snapshots. Override with
`--mongo-database` / `--mongo-collection`. `--mongo-uri-env NAME` selects a different
environment variable. No URI/password command-line argument or automatic import exists.
Connection errors are sanitized; URI/credentials are not rendered. PyMongo is needed
only for this backend; a finite five-second client operation timeout is used.

## Output and exit contract

| Exit | Meaning |
|---|---|
| 0 | Requested scope passed; inspect mode/completion before interpreting validation |
| 1 | Invalid DSL syntax, resolution, types, configuration or failed/error constraints |
| 2 | Usage, unreadable/malformed input, catalog/profile, resource or infrastructure failure |

`--format json` emits one report with `report_version: 1`, command, stage, status,
parser and diagnostics. Validation adds mode/computer and, after materialization,
completion, instance identities, selected options and ordered requirement outcomes.
False requirements carry their else message; evaluation errors carry structured
diagnostics instead. Multiple blocks and repeated applies retain their occurrences.
Source spans are the existing half-open Unicode offsets and one-based line/column.
Decimals are encoded as `{"decimal":"1.25"}`; AST nodes include `node_type`.
This output is an inspection/report format, not a replacement AST input contract.

Reports go to stdout. Argument syntax errors use argparse's stderr usage and exit 2,
even when JSON was requested. Profile/catalog errors are operational input errors,
not fabricated DSL spans. Unexpected programming exceptions are not silently treated
as successful or invalid hardware. No stdin input, batch mode, GUI or report-file
writer is added; shell redirection can capture stdout.

## Execution limits

On Windows the default is `--parser bounded`, using the approved isolated parser
service and 128 KiB input limit, 512 MiB job memory cap and ten-second deadline.
Bounded failure does not silently retry in process. `--parser in-process` explicitly
selects the portable parser; it is the default outside Windows. That path has no
hard parser process budget. Catalog loading, semantic validation and report rendering
are in-process, so the CLI makes no whole-pipeline hard memory/time guarantee.
Deep output serialization may return a resource error even after parsing succeeds.

## Acceptance and boundaries

See STEP_4_8_VERIFICATION.md and STEP_4_8_APPROVAL_RECORD.md. Frozen specifications,
existing production contracts and earlier tests are unchanged. Starter hardware
remains synthetic. This closes the authorized Phase 4 implementation sequence;
new features or a separate freeze require explicit authorization.
