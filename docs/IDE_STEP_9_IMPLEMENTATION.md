# IDE Step 9 — real hardware starter catalog

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

## What is new

18 real products (two per category) are available through the existing catalog picker:

| Category | Products |
|---|---|
| CPU | AMD Ryzen 5 7600; Ryzen 7 7700 |
| RAM | Kingston ValueRAM KVR48U40BS6-8; KVR48U40BS8-16 (single DDR5 modules) |
| SSD | Samsung 990 PRO 1 TB; 2 TB, without heatsink |
| HDD | Seagate BarraCuda ST1000DM010; ST2000DM008 |
| GPU | MSI RTX 4060 VENTUS 2X BLACK 8G OC; RTX 3060 VENTUS 2X 12G OC |
| Fan | Noctua NF-A12x25 PWM; NF-A14 PWM (12 V variants) |
| Motherboard | MSI PRO B650-P WIFI; PRO B650M-A WIFI |
| PSU | Corsair RM650 CP-9020233; RM750 CP-9020234 (2021 series) |
| Chassis | Fractal Design Pop Air; Pop Mini Air, RGB Black TG Clear Tint |

These are examples for using the DSL, not a ranked shopping list. Product availability,
prices and complete build suitability were not assessed. Only a subset of each
product's specifications is included. Manufacturer sources, checked dates, covered
fields and normalization/omission notes are in [sources.json](../data/real_hardware/sources.json).
See the readable [source index](../data/real_hardware/README.md).

## Start or restart the IDE

Save your current project before restarting. Stop your existing backend with Ctrl+C
in its own terminal, then run from PowerShell:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token: at least 32 ASCII characters'
# Only needed when using the Mongo catalog:
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://127.0.0.1:27017'
.\.venv311\Scripts\python.exe -m hardware_dsl_ide
```

Open http://127.0.0.1:8765, refresh the page and connect with that token.
No new dependencies are needed. If HARDWARE_DSL_IDE_CONFIG points to a custom
configuration, it must include the new aliases from data/ide/backend.json, or unset
that override to use the project default.

## Create a computer with real products

1. Click **Author a computer**.
2. Under Validation setup, choose **real-json** and **real-types**. Start with
   **Draft** mode and **No profile**. The completion profiles remain illustrative.
3. Expand **Browse catalog products**, then click **Load catalog**.
4. Choose CPU, enter `7600` in Product search and click **Search products**.
5. Select AMD Ryzen 5 7600 and inspect its recorded properties.
6. Enter `MainCPU` as New instance name; click **Add selected product**.
7. Repeat for other categories, using unique local names such as Board and Memory.
8. Click **Apply draft**, then **Validate computer**.
9. **Save project** retains editable forms. **Download DSL** exports source.

The picker stores the product ID in ModelRef; your instance name is separate. It
does not copy catalog properties into the draft or automatically add constraints.
A passed draft checks only the supplied data/profiles and declared rules.

## Try the supplied examples

For editable forms, click **Open project** and select:
`data/real_hardware/real-desktop.hardware-project.json`.
It supplies nine fixed components. Select real-json and real-types, Apply draft,
then Validate computer. This project contains no compatibility rules because the
current editable subset cannot retain them. Do not interpret its passing result
as a compatibility test.

For explicit rules, click **Open .dsl** and select `data/real_hardware/desktop.dsl`.
It opens in the source-backed viewer and checks CPU socket equality, RAM generation,
and baseline GPU length clearance. Choose real-json and real-types and Validate.
The expected result is three passing requirements in Draft mode, with profile_missing.
These checks do not cover BIOS support, memory QVL, cooler fit, power/connectors,
PSU clearance, radiator interference or full physical assembly. The example includes
a case fan, which does not substitute for a CPU cooler.

**Load starter** intentionally continues to load the fictional example; use
starter-json and starter-types for that example. Project files do not remember the
catalog/profile selection, so choose them again after opening a file.

## Use MongoDB

The real snapshot was imported into the existing local MongoDB as
`hardware_dsl.catalog_snapshots`, revision `real-hardware-v1`. Existing synthetic
snapshots were retained. Choose **real-mongo**, keep **real-types**, and click
**Load catalog** again. JSON and Mongo contain the same catalog text and IDs.

For another local installation, or to verify an existing import:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://127.0.0.1:27017'
.\.venv311\Scripts\python.exe -m hardware_dsl_ide.seed_real_catalog
```

The helper inserts only a missing revision, verifies an identical existing revision,
and refuses conflicting content. It never updates or deletes snapshots. An interrupted
write can be checked by rerunning. Concurrent import collisions fail safely; retry
verifies the stored content. If Mongo is unavailable, select real-json to keep working.
Credentials remain in environment configuration, not project files.

## Data and implementation choices

- The existing catalog schema, APIs, grammar, AST and core engine are unchanged.
- Real data lives separately from the synthetic starter and tests.
- `real-types` is a separate profile based on existing field definitions, adding
  GiB (1,073,741,824 bytes) for binary RAM/VRAM. SSD/HDD use decimal GB.
- RAM Frequency is omitted rather than treating DDR5-4800 transfers as 4800 MHz.
- GPU TDP is omitted: the sources describe board consumption, including alternatives
  for the 4060. No automatic PSU sizing rule was added.
- Unrecorded fields stay absent, not null, zero or false. Referencing an absent
  property cannot establish compatibility; the pipeline reports the missing data.
- Provenance is a local sidecar, not an extra catalog schema field or runtime property.
- Updating data requires a new reviewed snapshot revision and corresponding aliases;
  do not silently change a published revision or reuse IDs for different products.

New files: data/real_hardware/*, seed_real_catalog.py, test_real_catalog.py and Step 9
documents. Updated: backend.json aliases, footer wording, catalog-choice assertion,
README, documentation index and status records. No package installation or commit.
Verification and limitations are recorded in [Step 9 verification](IDE_STEP_9_VERIFICATION.md).
Stop here before Step 10 configuration/bundle authoring.
