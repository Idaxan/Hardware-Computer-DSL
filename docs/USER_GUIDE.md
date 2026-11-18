# Computer Hardware DSL user guide

**Current implementation guide — 2026-11-18.**
This guide summarizes existing behavior; it does not amend frozen specifications.
Start with [documentation index](DOCUMENTATION_INDEX.md) for the complete record.

## What works

The tool reads textual computer descriptions, parses an AST, resolves reusable catalog
products, checks property types/units, materializes selected components and evaluates
declared compatibility rules. It runs from Python or a terminal, with JSON or MongoDB
catalogs. Desktop, Laptop and Server are syntax constructs; a complete validation
requires an appropriate supplied completion profile. There is no visual IDE yet.

Phase 4 is complete and approved for its documented scope. Phase 2/3 and Step 4.1
remain frozen; Steps 4.2-4.8 have not had a separate freeze action.

## Run the existing project

Open PowerShell in `C:\Users\IAN\Documents\ComputerHardwareDSL`. The existing
Python 3.11 environment needs no activation:

```powershell
.venv311/Scripts/python.exe -m hardware_dsl --help
.venv311/Scripts/python.exe -m hardware_dsl parse data/starter/desktop.dsl
.venv311/Scripts/python.exe -m hardware_dsl validate data/starter/desktop.dsl --catalog data/starter/catalog.json --types data/starter/types.json --computer Starter
```

Expected starter result: validation passed, nine instances, eight passing requirements,
**draft mode, completion profile missing**. This is successful checking of the declared
rules, not proof of a complete physically compatible computer. Add `--format json` for
machine-readable output. `parse --format json` includes the AST, node types and spans.
The installed `.venv311/Scripts/hardware-dsl.exe` accepts the same arguments.

For a fresh checkout with Python 3.11 installed, create a new environment only if needed:

```powershell
py -3.11 -m venv .venv311
.venv311/Scripts/python.exe -m pip install -r requirements-dev.txt
.venv311/Scripts/python.exe -m pip install --no-build-isolation --no-deps -e .
# Optional: only for MongoDB use
.venv311/Scripts/python.exe -m pip install -r requirements-mongo.txt
```

Agents need permission before installing additional dependencies. Do not recreate an
existing environment just to run a command. Other platforms use their venv executable;
runtime verification here is Windows-specific. See [CLI setup details](STEP_4_8_IMPLEMENTATION.md)
for the sandbox temporary-directory workaround.

## Understand the files

| File/input | Meaning |
|---|---|
| `.dsl` | Computer declarations, options, properties and requirements |
| Catalog JSON / Mongo revision | Reusable product identities and raw specifications |
| Type/unit profile JSON | Registered properties, types, units and normalization |
| Selections JSON | Chosen option names per configuration group |
| Completion profiles JSON | Required category counts/capabilities for a computer type |

Categories, catalog products and installed instances are distinct. `CPU` is a category,
`sample-cpu-a6` is a reusable product ID and `MainCPU` is a particular instance name.

```text
Desktop "SmallExample" {
    CPU MainCPU { ModelRef: "sample-cpu-a6" }
    Motherboard Board { ModelRef: "sample-motherboard-a-ddr5" }
    Constraints {
        require MainCPU.Socket == Board.Socket else "CPU socket mismatch"
    }
}
```

Save this as a new `.dsl` file and validate using the starter catalog/types with
`--computer SmallExample`. It is deliberately partial and should be used in draft mode.
The full [starter desktop](../data/starter/desktop.dsl) includes nine categories.

An inline component can use ordinary properties, for example `CPU MainCPU { Socket:
"SampleSocketA" TDP: 65 W }`. Configuration options support ModelRef, inline
Category/Specifications or Components bundles; see the authoritative
[Phase 3 language reference](PHASE3_LANGUAGE_INTERFACE.md). Inline definitions do not
automatically become persistent catalog products.

Ordinary property declarations have no commas between them. Arrays and object values
use commas. Category names are identifiers rather than reserved hardware keywords.
Units are checked semantically; parse success alone does not establish a known unit
or correct dimension. Chained comparisons are not supported. Multiple Constraints
blocks and repeated ruleset applications all contribute requirements.

## Selections and complete mode

For a configuration group named Memory with option DualKit, a selections file contains:

```json
{"Memory": ["DualKit"]}
```

Pass it with `--selections choices.json`. Use exact group/option names from the source;
unknown choices, quantity problems and selection-limit violations are errors. The
starter desktop contains fixed components, so it needs no choices file.

To check the starter against the existing illustrative desktop completion profile:

```powershell
.venv311/Scripts/python.exe -m hardware_dsl validate data/starter/desktop.dsl --catalog data/starter/catalog.json --types data/starter/types.json --computer Starter --mode complete --completion-profiles tests/fixtures/configuration/illustrative_completion_profiles.json --profile illustrative-desktop
```

This should report completion satisfied and passing requirements. The profile is
illustrative, not a manufacturer certification. A missing, mismatched or unsatisfied
profile cannot pass complete mode. No default Server completion profile is provided.

## Use the seeded MongoDB catalog

MongoDB stores data; PyMongo is the Python library used to access it. The seeded
server is localhost:27017, database hardware_dsl, collection catalog_snapshots,
revision starter-samples-v1.

```powershell
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://localhost:27017'
.venv311/Scripts/python.exe -m hardware_dsl validate data/starter/desktop.dsl --mongo-revision starter-samples-v1 --types data/starter/types.json --computer Starter
Remove-Item Env:HARDWARE_DSL_MONGO_URI
```

This command only reads. Mongo stores one immutable-by-API snapshot document containing
27 products as JSON text, not one document per product. In Compass filter by
`{"_id":"starter-samples-v1"}`. Do not replace old revisions: import a new revision
for new catalog data. See [catalog contents/provenance](../data/starter/README.md) and
[import/export APIs](STEP_4_7_IMPLEMENTATION.md). All starter products are synthetic.

## Interpret errors and limits

| Exit code | Meaning |
|---|---|
| 0 | Requested scope passed; still inspect draft/completion status |
| 1 | Syntax, resolution, typing, selection or constraint failure |
| 2 | Usage, file/profile/catalog, resource or infrastructure error |

Diagnostics identify the stage and source location when applicable. A false require
uses its else message; inability to evaluate it is an error, not ordinary false.
Argument mistakes print usage to stderr even with JSON output requested.

If a product is missing, check the exact ModelRef and revision. For unknown properties
or units, use the matching profile. For Mongo connection errors, check the server and
environment variable; credentials should never be pasted into source or committed.

Windows defaults to the bounded parser: 128 KiB source limit, 512 MiB parser job cap,
ten-second deadline plus other approved lexical/structural limits. See
[resource policy](STEP_4_2_RESOURCE_POLICY.md). `--parser in-process` opts out of that
isolated parser protection. Semantic validation/catalog loading have no equivalent
whole-pipeline hard memory/time guarantee.

## Evidence and next work

Latest recorded Step 4.8 affected run: 619 passed, one opt-in repository test skipped;
21 new CLI cases passed on both Python 3.11.9 and 3.15.2. Live MongoDB CLI validation
and installed command smoke checks also passed. This is not a claim that every test
was rerun as one suite. See [verification](STEP_4_8_VERIFICATION.md).
For next-stage visual editing, see the [proposed integration design](VISUAL_IDE_INTEGRATION.md).
