# Using the 40-product desktop catalog

2026-11-29. Beginner guide for the approved catalog expansion. There are five
products in each of eight categories: **40 products total**. The IDE exposes
only the new JSON catalog and its Mongo copy.

## 1. Understand what changed

| IDE choice | What it reads | Product count |
|---|---|---|
| complete-desktop-json | Local JSON, revision complete-desktop-v2 | 40 |
| complete-desktop-mongo | The same revision stored in local MongoDB | 40 |

Both choices contain the same products. Choose JSON for the simplest workflow
and for publication. Choose Mongo when you want to browse or validate using the
database. Changing between them does not add or remove components in your draft.

The catalog is stored at:

```text
C:\Users\IAN\Documents\ComputerHardwareDSL\data\complete_desktop_v2\catalog.json
```

The full [product reference](../data/complete_desktop_v2/PRODUCTS.md) lists all
40 IDs, their specifications and manufacturer sources. The eight categories are
CPU, Motherboard, RAM, SSD, GPU, PSU, Chassis and CPUCooler. HDD and case fans are
not added in this expansion. The language can still support other categories.

Old catalogs are absent from the active menu. Historical data and already-published
versions are retained so their meaning does not change.

## 2. Start and connect

Save any browser draft first. If the backend is already running, stop it with
Ctrl+C in its own terminal, then start it again to load the new configuration:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
.\Start-IDE.cmd
```

Keep that terminal running. Open the IDE address it prints, refresh an old tab,
paste its current session token into **Local session token**, and click **Connect**.

The Active catalog menu should contain only:

- `complete-desktop-json`
- `complete-desktop-mongo`

If you still see old catalogs, check that you restarted the backend from this
project and are not using a custom HARDWARE_DSL_IDE_CONFIG setting.

## 3. Load the working computer

Click **Load starter**. It opens an editable **CompleteDesktop** with seven fixed
components, three memory alternatives and 15 applied compatibility rules.

It selects the JSON catalog, Complete mode, the matching profiles, and Standard16.
You can edit the draft immediately. It does not publish anything.

Open **Validation** and check:

| Setting | Value |
|---|---|
| Active catalog | complete-desktop-json |
| Type & unit profile | complete-desktop-types |
| Validation mode | Complete |
| Completion profile | real-desktop-v1 |
| Computer | CompleteDesktop |
| MemoryChoice | Standard16 only |

Click **Validate computer**. Expect **passed**, **completion satisfied**, eight
active instances and 15 passed requirements.

The completion profile still has `v1` in its name because its required-hardware
policy did not change. The catalog revision is `complete-desktop-v2`.

## 4. Browse the five choices in each category

In Builder, click **Load catalog**, choose a product category and clear any search
filter. You should see five products for that category. Click a product card to
inspect its specifications. Repeat with another category.

The Catalog page is for maintaining product facts. Builder is for choosing which
products your computer uses. You do not need to edit the catalog to build a computer.

For a new fixed component, select its product, enter **New instance name**, and
click **Add selected product** (or use the existing drag-and-drop workflow).
For a replacement, use the next section so you do not accidentally add a second CPU,
motherboard or PSU.

## 5. Replace a fixed component while keeping its rules

Example: replace the processor with Ryzen 7 7700.

1. Return to Builder and find `CPU · MainCPU` in the editable component list.
2. Click its **Edit** button.
3. Keep Category `CPU` and Component name `MainCPU`.
4. Find the `ModelRef` property. Keep its type **string**, replace its value with
   `amd-ryzen-7700`, and leave its unit blank.
5. Click **Save component**.
6. Click **Apply & review** to regenerate the DSL from the draft.
7. On Validation, select exactly one RAM option and click **Validate computer**.

The rules still refer to `MainCPU`, so preserving the instance name preserves those
references. The new ModelRef loads the new processor's specifications.

Do not change the shared product's socket or dimensions just to make a failed
computer pass. Select compatible hardware or correct a fact using manufacturer
evidence through the catalog-review workflow.

## 6. Try these three example builds

The following are examples that pass the declared rules, not performance rankings
or purchasing recommendations. Start from Load starter for each build. Edit the
ModelRef of each named component as described above. RAM remains in MemoryChoice.

| Instance | Original starter | Compact example | Roomier example |
|---|---|---|---|
| MainCPU | amd-ryzen-7600 | amd-ryzen-7700 | amd-ryzen-9700x |
| Board | msi-mag-b650-tomahawk-wifi | msi-pro-b650m-a-wifi | msi-b650-gaming-plus-wifi |
| SystemDisk | samsung-990-pro-1tb | samsung-980-pro-1tb | samsung-990-pro-2tb |
| Graphics | msi-geforce-rtx-4060-ventus-2x-black-8g-oc | msi-radeon-rx-6600-mech-2x-8g | msi-geforce-rtx-4060-ti-ventus-2x-black-8g-oc |
| Supply | corsair-cp-9020233 | corsair-cp-9020262 | corsair-cp-9020235 |
| Case | fractal-pop-air-rgb-black-tg | fractal-pop-mini-air-rgb-black-tg | fractal-pop-xl-air-rgb-black-tg |
| Cooler | noctua-nh-u12s-redux | noctua-nh-u12s | noctua-nh-u12a |

The compact example pairs a smaller motherboard with a smaller case and a shorter
PSU. Using the starter's larger board or longer PSU in that case should fail.

For each build, Apply & review, validate Basic8, then Standard16, then Expanded32.
Uncheck the previous option each time. All three selections should pass the
current profiles and rules. Save each project under a different downloaded filename.

The starter's Expanded32 remains **one 32 GiB module**, not two 16 GiB modules.

## 7. Add a different RAM alternative

The catalog offers five RAM products, but the starter deliberately exposes three
options. To offer another one in your computer:

1. Expand **Configuration alternatives** in Builder.
2. In `MemoryChoice`, click **Add option**.
3. Name it `Value16`.
4. Click **Add bundle entry**.
5. Set Catalog ModelRef to `kingston-kvr48u40bs8-16`.
6. Set Quantity to `1` and Instance prefix to `Memory`.
7. Keep the group's minimum and maximum selected options at `1`.
8. Apply & review, select only Value16, and validate.

It materializes as `Memory_1`, so the existing memory rules still work. This is
another 16 GiB DIMM product, not a second simultaneous RAM module. Catalog capacity,
generation and form factor are checked; operating speed and QVL are not.

Adding a product to the catalog does not automatically add it as a website option.
Only the alternatives in a published computer model become customer choices.

## 8. Understand and test compatibility failures

The starter applies `RealDesktopChecks` using:

```text
Constraints {
    apply RealDesktopChecks
}
```

It checks CPU/board sockets, memory generation/form factor, board/case fit, cooler
mounting and height, GPU length, PSU recommendation/cable availability/fit, and the
single-module and primary-SSD slot assumptions. See the [15-rule walkthrough](COMPLETE_DESKTOP_WALKTHROUGH.md#6-enter-the-compatibility-rules)
for the exact fields and how to enter them manually.

Try these errors on a saved copy of the compact example:

| Deliberate change | Expected failed rule | Why |
|---|---|---|
| Change Board to msi-mag-b650-tomahawk-wifi | Motherboard does not fit | An ATX board is outside Pop Mini Air's supported forms. |
| Restore the compact board; change Supply to corsair-cp-9020233 | PSU exceeds case length | The PSU is 160 mm; the case allows 150 mm. |

Apply and validate after each change. The Validation page identifies the failed
rule and involved hardware. Restore the compatible product and validate again.

**Completion satisfied** means required categories are present. A configuration
can still fail a compatibility rule. Missing specification facts are type errors,
not evidence of compatibility.

The rules cover the stated single-RAM/single-SSD build. Additional modules, drives,
GPUs or changed instance names require reviewing the rules. Socket equality does
not verify BIOS support. Cooler height does not verify cooling performance or RAM
clearance. PSU recommendation does not calculate total system power.

## 9. Use MongoDB

Select Active catalog **complete-desktop-mongo**, load the catalog again, then
validate the same computer and selection. Expect the same product facts and result.
The MongoDB service must be running locally at port 27017 unless you deliberately
configured a different server.

The v2 snapshot has been copied locally. To check connectivity later:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
.\.venv311\Scripts\python.exe -m hardware_dsl_ide --check-mongo
```

Expected: `complete-desktop-mongo: OK, 40 products, revision complete-desktop-v2`.

To recreate a missing snapshot on this laptop, the repeatable local import is:

```powershell
.\.venv311\Scripts\python.exe scripts/seed_complete_desktop_mongo.py
```

It inserts the revision once and verifies exact readback. Running it again checks
the existing revision; it does not replace or delete catalog data. An unequal
existing revision is reported as an error. JSON and Mongo are snapshots, not a
continuous synchronization service.

## 10. Publish your computer

1. Save the editable project.
2. Switch Active catalog back to **complete-desktop-json**. Publication currently
   requires JSON, even if you tested using Mongo.
3. Apply any outstanding draft changes and validate every option you intend to offer.
4. Select the desired option for the publication request.
5. Click **Validate & publish**.
6. Review the dialog and select a model ID and unused version number.
7. Click **Confirm & publish version**.

Your existing publication is `completedesktop`, version `1`. To update that model,
use `completedesktop`, version `2` if unused. Use a new ID for a separate computer.
The success message must show the actual ID/version you chose.

For that example the new saved folder would be:

```text
C:\Users\IAN\Documents\ComputerHardwareDSL\data\published_models\completedesktop\v2
```

The folder `data\complete_desktop_v2` is the **catalog**, not your published model.
Already-published v1 computers keep their old catalog snapshot. A new publication
pins the new catalog and profiles. Nothing is published automatically by this guide.

## 11. Tell the website which version to display

Keep the DSL backend running. Stop Vite with Ctrl+C in its own terminal if needed,
then run in the website terminal:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL\integrations\Jastax-Technologies-DSL
$secureToken = Read-Host 'Paste the current backend session token' -AsSecureString
$credential = [System.Management.Automation.PSCredential]::new('local', $secureToken)
$env:DSL_TOKEN = $credential.GetNetworkCredential().Password
$env:DSL_BASE_URL = 'http://127.0.0.1:8765'
$env:DSL_MODEL_ID = 'completedesktop'
$env:DSL_MODEL_VERSION = '2'
npm.cmd run dev
```

Set the version to `2` only after you actually publish version 2. Use the exact
ID from the success message: `completedesktop` and `complete-desktop` differ.

Open the Vite address plus `/build/desktop`, normally
<http://127.0.0.1:5173/build/desktop>. Check the name/options and click **Validate
configuration**. `/api/configurator/model` shows the model JSON returned through
the website adapter. It does not expose the backend session token.

Keep both servers running. When the backend token changes, update DSL_TOKEN and
restart Vite. A failed fetch may mean a server stopped; an unavailable model can
also mean an incorrect token, ID or version. Website prices/stock remain demo data.

## 12. Where to inspect the facts and results

- [All 40 products with specifications and sources](../data/complete_desktop_v2/PRODUCTS.md).
- [Data assumptions and limits](../data/complete_desktop_v2/README.md).
- [Test results and changed files](DESKTOP_CATALOG_V2_VERIFICATION.md).
- [Original detailed rule-entry instructions](COMPLETE_DESKTOP_WALKTHROUGH.md).

Passing means the modeled facts and declared rules passed. It does not certify
every physical combination, BIOS version, thermal condition, cable allocation,
memory speed or checkout readiness.
