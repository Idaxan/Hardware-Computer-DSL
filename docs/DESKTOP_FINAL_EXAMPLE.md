# Desktop Final: import, choose hardware, validate and publish

Created 2026-11-30. Example only; does not replace Load starter or publish automatically.

## Files

- [Editable IDE project JSON](../ide/examples/desktop-final.hardware-project.json): open this in the IDE.
- [Generated DSL](../ide/examples/desktop-final.dsl): equivalent language source.
- [Validation request JSON](../ide/examples/desktop-final.validate-request.json): complete POST body for `/api/v1/validate`, including source, resource IDs and default selections. This is not an editable project or a published API response.

Desktop Final includes all 40 products from `complete-desktop-v2`, arranged in eight groups with five options each. Select exactly one per group. Each option creates one component, with quantity 1. Fifteen requirements in `DesktopFinalChecks` are applied by the model's Constraints block. References use generated instance names such as `MainCPU_1`, `Board_1` and `Memory_1`.

## Use in the IDE

1. Start the service with `Start-IDE.cmd`, open the IDE and connect using the current token.
2. Save your existing work. Click **Open project** and choose `ide/examples/desktop-final.hardware-project.json`.
3. Click **Apply & review** to generate and parse the source.
4. Select computer **Desktop Final**. Set catalog **complete-desktop-json**, type profile **complete-desktop-types**, completion profile **real-desktop-v1**, and mode **complete**.
5. Select one option in every group. For the verified default build use the following table.

| Group | Default option | Hardware |
|---|---|---|
| ProcessorChoice | Ryzen5_7600 | AMD Ryzen 5 7600 |
| MotherboardChoice | B650M_Pro | MSI PRO B650M-A WIFI |
| MemoryChoice | DDR5_5600_16GiB | One Kingston 16 GiB DDR5 DIMM |
| StorageChoice | Samsung990_1TB | Samsung 990 PRO 1 TB |
| GraphicsChoice | RTX4060_8GiB | MSI RTX 4060 VENTUS 2X BLACK 8G OC |
| PowerSupplyChoice | RM750e | Corsair CP-9020262, 750 W |
| CaseChoice | PopAir | Fractal Pop Air RGB Black TG |
| CoolerChoice | NH_U12S_Redux | Noctua NH-U12S redux |

6. Open **Validation** and click **Validate computer**. Expected result: **passed**, completion **satisfied**, eight active components and fifteen passing requirements.
7. Change options and validate again. The existing project format saves the editable choices and rules, but does **not** save selected options, resource settings or tokens. Set these after reopening. The companion validation-request JSON preserves the default request for API use; importing it as an IDE project is unsupported.

For MongoDB validation, choose **complete-desktop-mongo** instead, with the same type/completion profiles. MongoDB must be running and contain revision `complete-desktop-v2`. This example does not modify either catalog.

## What compatibility means here

The rules check sockets, memory generation/form factor, motherboard fit, cooler mounting/height, GPU length, PSU recommendation/cables/form factor/length, and the primary M.2 storage slot/interface. They are explicit model rules, not constraints automatically attached to every product.

Not every combination passes. For example, **PopMiniAir + B650_Tomahawk** fails motherboard fit; **PopMiniAir + RM650** fails PSU length. Use **B650M_Pro** or **B650M_Mortar** and **RM750e** for this compact case. All options can individually replace the corresponding default choice and pass the implemented checks.

This model deliberately uses one RAM module and one SSD. It does not claim thermal certification, BIOS/QVL verification, RAM speed negotiation, full power-budget calculation, or validation of extra drives/modules. Catalog specifications and fit assumptions are documented in the [product reference](../data/complete_desktop_v2/PRODUCTS.md).

## Publish when ready

1. Use **complete-desktop-json** for publication; publication currently requires JSON.
2. Select and validate the desired configuration.
3. Click **Validate & publish**, choose model ID `desktop-final` and version `1` if unused, then **Confirm & publish version**.
4. Only after publication succeeds, configure the separate website server with `DSL_MODEL_ID=desktop-final` and the actual published `DSL_MODEL_VERSION`, together with its existing DSL server address and token. Restart that website server.

Publishing preserves the model's option groups; it does not certify every combination. The website should validate each customer's actual selection. No publication, website configuration change or server startup was performed while creating this example.

See the [catalog walkthrough](DESKTOP_CATALOG_V2_GUIDE.md) for server and website commands.

## Verification

Command: `.\.venv311\Scripts\python.exe -m pytest tests/ide/test_desktop_final_example.py -q`

Result: **44 passed, 0 failed**, 3.81 seconds on the project's Python 3.11 environment. One existing Starlette/HTTPX deprecation warning; no dependency changes.

Checks cover project codec save/open equivalence, JSON-to-DSL equivalence, all 40 catalog IDs represented, default validation through the real API and bounded parser, every option individually against the default build, two incompatible combinations, and a missing required selection. The full 390,625 combinations were not exhaustively tested. Live MongoDB and browser interaction were not rerun for this example.

Only new example files, this guide and `tests/ide/test_desktop_final_example.py` were added. No production code, frozen specifications, catalog data, existing starter or published versions changed.
