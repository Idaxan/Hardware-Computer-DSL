# Complete desktop: build, validate and publish

2026-11-29 — User walkthrough for the real-desktop completeness milestone,
implemented and awaiting owner review. This guide does not approve or freeze it.

Current catalog update: the same IDE aliases now use **complete-desktop-v2**,
with 40 products (five per category), and **Load starter** opens this editable
example with its Complete-mode settings. See the [new catalog guide](DESKTOP_CATALOG_V2_GUIDE.md)
for product alternatives, Mongo use and publishing a new version. The component
IDs and 15 rules below remain valid.

## 1. What you will create

You will create **CompleteDesktop**, with seven fixed components and a choice of
8, 16 or 32 GiB of memory. You will apply 15 compatibility checks, verify required
hardware in **Complete** mode, and publish a version for the local website.

This is a separate example from LearningDesktop and IdaxanComputer. Keep your
existing project saved. The older walkthrough uses Draft mode and different RAM
bundles; use the names and profiles in this guide together.

Four things work together:

| Part | What it does |
|---|---|
| Catalog | Supplies product specifications when you use a ModelRef. |
| Type/unit profile | Checks that required specification fields exist and have suitable types and units. |
| Completion profile | Checks that the required hardware categories are present. |
| Applied compatibility rules | Compare the selected components, such as CPU socket against motherboard socket. |

Adding a product does **not** automatically add compatibility rules. A passing
result means the selected profiles and declared rules passed. It is not a complete
physical certification of a computer.

## 2. Start the IDE

Save any open project first. In PowerShell, run:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
.\Start-IDE.cmd
```

If an older backend is running, stop it with Ctrl+C in its own terminal before
starting this one. Restarting loads the new catalog/profile registrations.

Keep this terminal open. Open the IDE address printed by the launcher, enter the
**Local session token** from the terminal, and click **Connect**. Refresh an
already-open IDE after restarting, then reconnect.

Select **Active catalog: complete-desktop-json**. This focused catalog contains
the facts required by this example. The broader catalog and Mongo mirror are
separate resources; selecting them is not equivalent.

## 3. Choose the quick or manual path

**Quick path — recommended for the first run:** click **Load starter**. It opens
the editable CompleteDesktop and selects its profiles and Standard16. Alternatively,
click **Open project** and select:

```text
C:\Users\IAN\Documents\ComputerHardwareDSL\ide\examples\complete-desktop.hardware-project.json
```

The components, options and rules are already entered. Read sections 4–7 to
understand them, then perform validation in section 8.

**Manual path:** click **Author a computer**, choose model type **Desktop**, enter
computer name **CompleteDesktop**, and click **Done**. Follow sections 4–7.

Use Open project for the editable JSON. **Open .dsl** displays source but does
not reconstruct an editable visual draft. The corresponding generated source is
[complete-desktop.dsl](../ide/examples/complete-desktop.dsl).

## 4. Add the seven fixed components

In Builder, click **Load catalog**. Search for each product ID below. Click its
card, close the product-details drawer, enter the exact **New instance name**,
then click **Add selected product**. Repeat for all seven rows.

| Category | Instance name | Product ID | Plain-language role |
|---|---|---|---|
| CPU | MainCPU | amd-ryzen-7600 | Processor: executes the computer's instructions. |
| Motherboard | Board | msi-mag-b650-tomahawk-wifi | Connects the parts and provides sockets and slots. |
| SSD | SystemDisk | samsung-990-pro-1tb | Stores the operating system, programs and files. |
| GPU | Graphics | msi-geforce-rtx-4060-ventus-2x-black-8g-oc | Handles graphics and display output. |
| PSU | Supply | corsair-cp-9020233 | Power supply: provides electrical power to the parts. |
| Chassis | Case | fractal-pop-air-rgb-black-tg | Enclosure: determines how much space the parts have. |
| CPUCooler | Cooler | noctua-nh-u12s-redux | Removes heat from the processor. |

Do not add fixed RAM: it will come from the selected option. A case fan is not a
CPU cooler. This example does not add a separate HDD or case-fan instance.

Keep capitalization exactly as shown: `Case` and `case` are different names.
Renaming a component does not automatically update the rules that reference it.

For example, the first product generates:

```text
CPU MainCPU { ModelRef: "amd-ryzen-7600" }
```

`CPU` is its category, `MainCPU` is its name in this computer, and the ModelRef
identifies the reusable catalog product. You do not need to copy its specifications
into the component editor.

## 5. Create the three memory alternatives

Expand **Configuration alternatives** and click **Add configuration group**.
Set Group name to `MemoryChoice`, Minimum selected options to `1`, and Maximum
selected options to `1`. These limits mean exactly one alternative must be chosen.

Rename the initial option to `Basic8`. Use **Add option** for `Standard16` and
`Expanded32`. For each option, click **Add bundle entry** and enter:

| Option name | Catalog ModelRef | Quantity | Instance prefix |
|---|---|---|---|
| Basic8 | kingston-kvr48u40bs6-8 | 1 | Memory |
| Standard16 | kingston-kvr56u46bs8-16 | 1 | Memory |
| Expanded32 | kingston-kvr56u46bd8-32 | 1 | Memory |

Each option contains **one physical memory module**: 8, 16 or 32 GiB respectively.
Quantity counts modules, not gigabytes. In this guide Expanded32 is one 32 GiB
module, unlike the older tutorial's two 16 GiB modules.

The prefix `Memory` creates the active instance `Memory_1` during validation.
All three alternatives use this prefix, so the same rules work for every choice.
Only the chosen alternative becomes active. Remove accidental empty options or
bundle entries before continuing.

## 6. Enter the compatibility rules

Expand **Compatibility rules**, click **Add reusable ruleset**, and name it
`RealDesktopChecks`. Fill the initial requirement, then use **Add ruleset
requirement** for the remaining fourteen.

For every row below, choose **Left type: reference**. Choose **Right type:
reference**, except rows 12 and 13, where Right type is **number** and Right value
is `1`. Leave all unit input fields blank: referenced catalog values already
carry their modeled units, and slot counts are unitless. Choose the operand type
before entering its value.

| # | Left value / reference | Operator | Right value / reference | Failure message |
|---|---|---|---|---|
| 1 | MainCPU.Socket | == | Board.Socket | CPU socket mismatch |
| 2 | Memory_1.Standards | contains | Board.RAM_Type | Memory generation mismatch |
| 3 | Memory_1.FormFactor | == | Board.RAM_FormFactor | Memory form factor mismatch |
| 4 | Case.SupportedFormFactors | contains | Board.FormFactor | Motherboard does not fit |
| 5 | Cooler.SupportedSockets | contains | MainCPU.Socket | Cooler mounting socket mismatch |
| 6 | Cooler.Height | <= | Case.MaxCoolerHeight | CPU cooler exceeds case height |
| 7 | Graphics.Length_mm | <= | Case.MaxGPU_mm | GPU exceeds case length |
| 8 | Supply.Wattage | >= | Graphics.RecommendedPSU | PSU below GPU manufacturer recommendation |
| 9 | Supply.PCIe8PinCableCount | >= | Graphics.PCIe8PinRequired | Insufficient PCIe 8-pin power cables |
| 10 | Case.SupportedPSUFormFactors | contains | Supply.FormFactor | PSU form factor mismatch |
| 11 | Supply.Length_mm | <= | Case.MaxPSULength | PSU exceeds case length |
| 12 | Board.RAMSlots | >= | 1 | This single-module example needs one memory slot |
| 13 | Board.PrimaryM2Slots | >= | 1 | This example needs the primary M.2 slot |
| 14 | Board.PrimaryM2FormFactors | contains | SystemDisk.FormFactor | SSD does not fit primary M.2 slot |
| 15 | SystemDisk.Interface | == | Board.PrimaryM2Interface | SSD interface mismatch |

How to read these checks:

- `==` means equal. The CPU and board need matching sockets; the memory module
  also needs the board's modeled memory form factor.
- `contains` means a list includes an item. A case may accept several board sizes;
  the selected board's size must be in that list.
- `<=` means no larger than. Cooler, GPU and PSU dimensions must fit their modeled
  case allowances.
- `>=` means at least. The PSU rating must meet the GPU manufacturer's recommended
  system PSU rating, and modeled power cables must cover this GPU's requirement.

Rows 12 and 13 check space for this example's **one memory module and one SSD**.
They do not count arbitrary extra components. If you change quantities or add
drives/GPUs/modules, review the rules rather than assuming these checks cover them.
The PSU recommendation is not a calculation of total system power consumption.

## 7. Apply the ruleset to the computer

Defining a ruleset alone does not run it.

In **Compatibility rules**, click **Add Constraints block**, then **Apply
ruleset**. Enter `RealDesktopChecks` in **Applied ruleset name**.

The generated source must contain this block **inside** `Desktop "CompleteDesktop"`:

```text
Constraints {
    apply RealDesktopChecks
}
```

The reusable `Ruleset RealDesktopChecks { ... }` definition appears before the
Desktop declaration. The Constraints block connects it to this particular computer.

## 8. Validate every choice

Click **Apply & review** to generate and parse the current draft. On Validation,
choose these exact settings:

| Setting | Value |
|---|---|
| Active catalog | complete-desktop-json |
| Type & unit profile | complete-desktop-types |
| Validation mode | Complete |
| Completion profile | real-desktop-v1 |
| Computer | CompleteDesktop |
| MemoryChoice selection | Basic8 initially |

Click **Validate computer**. Expected:

- Result: **passed**.
- Completion: **satisfied**.
- Stage: **constraints**.
- Eight active component instances: seven fixed components plus `Memory_1`.
- Fifteen passed requirements.

Uncheck Basic8, select Standard16, and validate again. Then uncheck Standard16,
select Expanded32, and validate again. The IDE uses checkboxes, so ensure exactly
one is checked. All three choices should pass.

The completion profile requires CPU, Motherboard, RAM, SSD, GPU, PSU, Chassis and
CPUCooler. It checks minimum presence; compatibility comes from your applied rules.

### Try one deliberate error

First **Save project** so you can restore the passing example. In Builder, change
rule 1's operator from `==` to `!=`. Apply & review, restore the validation settings
if needed, and validate one choice. Expect a failed requirement with the message
`CPU socket mismatch` and references to MainCPU/Board. The deliberate rule now
requires the sockets to differ; this demonstrates the failure display.

Change it back to `==`, Apply & review, and validate again. Do not publish the
deliberately failing version. Alternatively, reopen the saved passing project.

## 9. Save your editable work

Click **Save project** to download the editable `.hardware-project.json` file.
Click **Download DSL** to save the generated source separately.

Browser edits are not automatically saved. Use **Open project** to resume visual
editing later. Publication saves a version for consumers; keep your editable
project too.

## 10. Validate and publish with the button

After checking all three options, select the option you want in the publication
request, for example Standard16. Keep the Complete-mode settings from section 8.

1. Click **Validate & publish** on Validation.
2. It validates the currently applied source and selections. If validation fails,
   fix the error and apply/revalidate before proceeding.
3. In the confirmation dialog, enter Published model ID `complete-desktop` and
   Version `1`, provided that version does not already exist.
4. Review the computer, catalog, profiles and selected option in the summary.
5. Click **Confirm & publish version**.

Nothing is published until you confirm. Publication revalidates the submitted
selection; it does not automatically test every possible combination. That is why
you checked all three choices in section 8.

Expected local publication folder:

```text
C:\Users\IAN\Documents\ComputerHardwareDSL\data\published_models\complete-desktop\v1\
```

The saved version includes a catalog snapshot and pinned profiles. Later changes
to the working catalog do not silently change this version. The existing
IdaxanComputer publication remains separate. If version 1 already exists, use a
new version; published versions cannot be overwritten.

The publication API requires a JSON catalog. `complete-desktop-json` meets that
requirement. Publishing does not automatically switch or deploy the website.

## 11. Display it on the local website

Keep the Python backend terminal running. Open a second PowerShell terminal. If
your website is already running, stop it in its own terminal with Ctrl+C first.

Run these commands in the website terminal:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL\integrations\Jastax-Technologies-DSL
$secureToken = Read-Host 'Paste the current IDE server token' -AsSecureString
$credential = [System.Management.Automation.PSCredential]::new('local', $secureToken)
$env:DSL_TOKEN = $credential.GetNetworkCredential().Password
$env:DSL_BASE_URL = 'http://127.0.0.1:8765'
$env:DSL_MODEL_ID = 'complete-desktop'
$env:DSL_MODEL_VERSION = '1'
npm.cmd run dev
```

Use the ID/version you actually published. `npm.cmd` avoids the blocked `npm.ps1`
script issue on your machine. These environment settings apply to this terminal
and its child server, so set them again in a new terminal when needed.

Open the address Vite prints, normally
[the desktop builder](http://127.0.0.1:5173/build/desktop). Expect **CompleteDesktop**
with MemoryChoice options Basic8, Standard16 and Expanded32. Choose an option and
click **Validate configuration**. Expect passed and completion satisfied. Repeat
for the other choices; changing the choice clears the previous validation result.

You can inspect [the website's model response](http://127.0.0.1:5173/api/configurator/model)
to confirm it reports `complete-desktop`, version 1. If Vite used another port,
use that port in both links.

The communication path is:

```text
Website browser -> website server -> local Python published-model API
                                       |
                                       +-> saved version and catalog snapshot
```

The website server attaches the private DSL token. Do not put it in frontend
JavaScript or a `VITE_*` variable. Restarting Python with a new token requires
updating DSL_TOKEN and restarting the website server.

The website's displayed prices and cart remain demo features. Passing these checks
does not verify prices, stock or checkout readiness. This is local publication,
not public internet deployment.

## 12. Common problems

| What you see | What to check |
|---|---|
| New catalog/profile missing | Save your draft, restart the backend, refresh and reconnect. |
| CONFIG_COMPLETION_PROFILE_MISSING | Select real-desktop-v1 with Complete mode. |
| CONFIG_COMPLETION_INCOMPLETE | Add the missing required category, including a CPUCooler; apply and validate again. |
| TYPE_MISSING_PROPERTY | Use this guide's curated catalog and products; older catalog records may lack required facts. |
| Unknown Memory_1 | Choose one option and ensure its Instance prefix is Memory. |
| Unknown Case or Supply | Match exact instance spelling and capitalization in the rules. |
| Selection-count error | Check exactly one MemoryChoice option. |
| Passed with fewer than 15 requirements | Check all rules exist and Constraints applies RealDesktopChecks. |
| Publication requires JSON | Select complete-desktop-json, then validate and publish again. |
| Version already exists | Publish a new version number and update the website setting. |
| Computer model unavailable | Check both servers, current token, exact published ID/version, and restart Vite after changing settings. |
| IDE_UNAUTHORIZED opening the Python API directly | A browser address-bar request lacks its token header; use the authenticated IDE or website adapter. |

## 13. Edit and publish the next version

Open your saved editable project. Make changes, Apply & review, and validate all
three choices again. Save your project. Publish `complete-desktop` version `2`.
Change DSL_MODEL_VERSION to `'2'` in the website terminal and restart Vite.
Version 1 remains available; editing the draft does not modify it.

If you adapt IdaxanComputer instead, work from a saved copy and reconcile its
component names, motherboard, cooler, RAM bundles and rules with this guide.
Changing only the completion-profile selector does not add missing hardware or facts.

## Scope and verification

The milestone's focused Python 3.11 run recorded **53 passed, zero failed**,
including all three choices, missing required hardware, absent specification
facts, incompatible values, and publication/validation in a temporary repository.
See [the implementation and verification record](REAL_DESKTOP_COMPLETENESS.md).
This guide does not create an actual publication or repeat rendered-browser testing.

These checks do not certify BIOS versions, memory QVL/speed/rank support, cooler
thermal performance, every connector allocation, secondary storage lane sharing,
GPU width/slot clearance or full-system peak power. The one-module/one-SSD rules
must be reviewed if you expand the reference build. Manufacturer provenance is
recorded in [the catalog notes](../data/complete_desktop_v1/README.md).
