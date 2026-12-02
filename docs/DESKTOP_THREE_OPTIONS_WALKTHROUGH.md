# Create, validate and publish your first three-option desktop

2026-11-24. Beginner walkthrough for the current local IDE and connected website.

## What you will build

One computer called **LearningDesktop**, with one **MemoryChoice** group containing
three alternatives: **Basic8**, **Standard16**, and **Expanded32**. The customer
chooses exactly one. These are three RAM configurations of one desktop, not three
separate computers or three alternatives for every component.

This is a complete software workflow using existing real catalog products. It is
not a purchase recommendation or a fully verified physical build. The current
catalog has partial specifications; cooling, BIOS support, electrical connectors,
full power budgets and all clearance conditions are not comprehensively checked.

Prepared files in this project:

- `ide/examples/learning-desktop.hardware-project.json`: editable IDE project.
- `ide/examples/learning-desktop.dsl`: generated source for parsing/publication.

Open the project JSON to edit visually. Opening a DSL file provides a read-only
source-backed preview; it does not recreate the editable project automatically.

## 1. Understand the parts

| Part | Plain-language purpose | Example instance name |
|---|---|---|
| CPU | Executes programs | MainCPU |
| Motherboard | Connects the parts; determines sockets and interfaces | Board |
| RAM | Temporary working memory; contents are lost when power is off | Memory_1, optionally Memory_2 |
| SSD | Persistent storage for the operating system and applications | SystemDisk |
| HDD | Additional persistent storage; optional for this example | ArchiveDisk |
| GPU | Processes graphics | Graphics |
| PSU | Supplies electrical power | Supply |
| Chassis | The enclosure that parts must fit inside | Case |
| Fan | Moves air through the case; this catalog item is not a CPU cooler | CaseFan |

**Catalog product ID** identifies reusable hardware, such as `amd-ryzen-7600`.
**Instance name** identifies its role in this computer, such as `MainCPU`.
**ModelRef** connects the instance to that product. Rules refer to instance names
and properties, such as `MainCPU.Socket`.

Adding a product loads its specifications. It does not invent compatibility rules.
Three separate checks exist:

1. Type/unit profile: is a property a valid number/string/quantity of the expected type?
2. Completion profile: does the selected computer contain required capabilities?
3. Declared compatibility rules: do the comparisons you wrote hold for this selection?

## 2. Start the IDE

Open PowerShell (terminal A):

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
.\Start-IDE.cmd
```

Keep it running. Open `http://127.0.0.1:8765`, paste the current session token and
click **Connect**. If an older server is running, stop it with Ctrl+C in its own
terminal first. Save existing browser drafts before refreshing.

Select **real-json** under **Active catalog**. We use JSON because computer
publication currently supports JSON catalogs; the same real products are also
available through real-mongo for browsing. There is no need to modify Mongo here.

## 3. Choose a starting method

**Fast path:** click **Open project** and choose:

```text
C:\Users\IAN\Documents\ComputerHardwareDSL\ide\examples\learning-desktop.hardware-project.json
```

You can inspect all fields, groups and rules below, then skip to section 7.

**Build it yourself:** click **Author a computer**. In Computer settings choose
**Desktop**, name it **LearningDesktop**, and click **Done**. Follow sections 4–6.

## 4. Add the fixed hardware

In Computer Builder, click **Load catalog**. Search by the exact product ID below,
click its card to select it, then close the product-details drawer. Enter the
specified **New instance name**, and click **Add selected product**. Repeat for all
eight rows. The keyboard/button workflow is easiest for learning; dragging is also
available. Do not add RAM here because it belongs to the selectable options.

| Instance name | Product ID to search |
|---|---|
| MainCPU | amd-ryzen-7600 |
| Board | msi-pro-b650-p-wifi |
| SystemDisk | samsung-990-pro-1tb |
| ArchiveDisk | seagate-st1000dm010 |
| Graphics | msi-geforce-rtx-4060-ventus-2x-black-8g-oc |
| CaseFan | noctua-nf-a12x25-pwm |
| Supply | corsair-cp-9020233 |
| Case | fractal-pop-air-rgb-black-tg |

Keep these names exactly: rules below use them. Renaming an instance does not
automatically rewrite references. Every fixed instance needs a unique name.

Each row generates a declaration similar to:

```text
CPU MainCPU { ModelRef: "amd-ryzen-7600" }
```

The catalog holds the specifications. You do not need to retype them in the
component editor. A ModelRef is not the name of your computer or a website ID.

## 5. Create three memory options

Expand **Configuration alternatives**, then **Add configuration group**.

- Group name: `MemoryChoice`
- Minimum selected options: `1`
- Maximum selected options: `1`

The current website supports exactly-one groups. These limits mean the customer
must choose one RAM option and cannot select two alternatives simultaneously.

Rename the initial option and use **Add option** for the other two. In each option,
click **Add bundle entry** and enter:

| Option name | Catalog ModelRef | Quantity | Instance prefix |
|---|---|---|---|
| Basic8 | kingston-kvr48u40bs6-8 | 1 | Memory |
| Standard16 | kingston-kvr48u40bs8-16 | 1 | Memory |
| Expanded32 | kingston-kvr48u40bs8-16 | 2 | Memory |

Quantity counts physical modules, not gigabytes. Basic8 has one 8 GiB module;
Standard16 has one 16 GiB module; Expanded32 has two 16 GiB modules, totaling 32 GiB.
The catalog describes individual modules, not a packaged two-module kit.

During validation the bundle prefix creates `Memory_1`, and for Expanded32 also
`Memory_2`. All alternatives deliberately share the prefix. Only the selected
alternative becomes active, so every selection provides `Memory_1` to the rules.

Do not leave an extra empty option or bundle entry. Remove accidental entries.

## 6. Add compatibility rules

Expand **Compatibility rules**. Click **Add reusable ruleset** and rename it
`DesktopChecks`. A ruleset is a reusable list of checks. Defining it alone does
not apply it to the computer; you will apply it after entering the checks.

The first requirement already exists. Fill it in using the first row below, then
click **Add ruleset requirement** three times for the remaining rows.

| Rule | Left type and value/reference | Operator | Right type and value/reference | Right unit | Failure message |
|---|---|---|---|---|---|
| Socket | reference: MainCPU.Socket | == | reference: Board.Socket | blank | CPU and motherboard sockets must match |
| Memory generation | reference: Memory_1.Standards | contains | reference: Board.RAM_Type | blank | First memory module generation must match the motherboard |
| GPU length | reference: Graphics.Length_mm | <= | reference: Case.MaxGPU_mm | blank | GPU exceeds baseline case clearance |
| Minimum first-module memory | reference: Memory_1.Capacity | >= | number: 8 | GiB | First memory module must have at least 8 GiB |

Leave Left unit blank for all four reference operands. Choose the operand type
before entering its value; changing type can reset some fields. For the last row,
enter `8` in Right value and `GiB` separately in Right unit.

What these mean:

- `==` means equal. A CPU socket must match the motherboard socket. This check
  alone does not verify the motherboard's BIOS support list.
- `contains` checks membership in a list. The RAM's Standards list must contain
  the motherboard's RAM_Type. It does not establish all memory compatibility.
- `<=` means less than or equal. The card length cannot exceed the catalog's
  baseline case allowance. Radiator or other obstruction conditions are not modeled.
- `>=` means greater than or equal. The first RAM module must have at least 8 GiB.
  This is a capacity policy, not an electrical compatibility check or total-memory sum.

The current GPU Length_mm and case MaxGPU_mm properties are numeric millimeter
fields; do not add a unit to their reference operands. Capacity uses a quantity
with a separate GiB unit.

Now click **Add Constraints block**, then **Apply ruleset**. Set Applied ruleset
name to `DesktopChecks`. This connects the checks to LearningDesktop.

The generated source contains:

```text
Ruleset DesktopChecks {
    require MainCPU.Socket == Board.Socket else "CPU and motherboard sockets must match"
    require Memory_1.Standards contains Board.RAM_Type else "First memory module generation must match the motherboard"
    require Graphics.Length_mm <= Case.MaxGPU_mm else "GPU exceeds baseline case clearance"
    require Memory_1.Capacity >= 8 GiB else "First memory module must have at least 8 GiB"
}
```

Inside the Desktop declaration:

```text
Constraints { apply DesktopChecks }
```

The memory rules check Memory_1 only. Expanded32 uses the identical catalog product
for Memory_2, but these rules do not independently inspect that second module.
If you later change its product, add suitable checks. Do not use `RAM.Capacity`
when multiple RAM instances are active: the category alias becomes ambiguous.

## 7. Apply and validate all three choices

1. Click **Apply & review**. This generates and parses DSL; parsing alone is not
   hardware validation. The IDE switches to Validation.
2. Choose Type & unit profile **real-types**.
3. Choose mode **Draft**, Completion profile **No profile**, Computer **LearningDesktop**.
4. Select only **Basic8** in MemoryChoice and click **Validate computer**.
5. Expect `passed`, four passed requirements, and nine materialized instances.
6. Uncheck Basic8, select Standard16, and validate again: four passed requirements,
   nine instances.
7. Uncheck Standard16, select Expanded32, and validate again: four passed requirements,
   ten instances, including Memory_1 and Memory_2.

The current IDE renders checkboxes even though this group requires exactly one.
Always uncheck the old choice. The website renders the group as a single choice.

**Completion will say profile_missing.** That is expected in this tutorial's Draft
mode. It means completeness was not established. The current real profile lacks
the richer facts and CPU cooler used by the new curated completeness example.
Choosing Complete mode is not a shortcut to certifying this build. For the new
complete-mode workflow, open the separate project in
[Real desktop completeness](REAL_DESKTOP_COMPLETENESS.md), using its matching
catalog/type/completion profiles. This original tutorial remains a Draft example.

To see errors safely:

- Select no memory option: validation should fail at configuration with a selection
  count diagnostic. Select one option to fix it.
- In the editor temporarily change the socket rule from `==` to `!=`, Apply, and
  validate again. It should fail because these two sockets match. The updated
  feedback lists MainCPU and Board as involved. Restore `==`, Apply, and revalidate.

Failed-rule hardware labels show the participants in a comparison, not which part
must be replaced. Clicking a participant opens its source location. Editing inputs
or selections clears stale validation highlights. Early resolution/type failures
may stop validation before compatibility checks; fix those first.

## 8. Save both editable work and source

Click **Save project** and keep the downloaded `.hardware-project.json` file.
Use Open project to resume editing later. Browser edits are not automatically saved.

After applying your latest changes, click **Download DSL** and keep `authored.dsl`.
The source file is what you publish. Save catalog edits separately if you make any;
this tutorial does not require catalog changes.

## 9. Publish a version to the local Python server

**Recommended: use the IDE button (added 2026-11-26).**

1. Apply your latest draft. On Validation select the computer, JSON catalog, type
   profile, mode and exactly one memory option as in section 7.
2. Click **Validate & publish**, beside Validate computer. If validation fails,
   correct the displayed errors; no publication is sent.
3. When validation passes, a confirmation dialog shows the exact computer,
   catalog, profiles/mode, completion status and selected options.
4. Enter Published model ID `learning-desktop` (or `idaxan-computer` for your own
   computer) and Version `1`. The ID is a website/publication identifier; your
   DSL computer name can remain `IdaxanComputer`.
5. Click **Confirm & publish version**. The server revalidates and saves the
   immutable snapshot. Existing versions are rejected; use version 2 for an update.
6. Read the success message for the saved ID/version and website settings.

The button uses the actual names in your draft, including `MemoryChoise` and
`standard16` if that is how you spelled them. No source-path or extra token entry
is needed. Changes invalidate the pending confirmation. Save project separately
for future editing. Publication does not automatically change the website server's
selected model or deploy anything publicly. Mongo catalogs must first have a
registered JSON revision selected for this workflow.

**Optional manual API alternative:** the commands below perform the same action
without the IDE button. Do not repeat them for an ID/version you already published.

Keep terminal A running. Open a second PowerShell terminal B:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$secureToken = Read-Host 'Paste the current IDE server token' -AsSecureString
$credential = [System.Management.Automation.PSCredential]::new('local', $secureToken)
$headers = @{ 'X-DSL-Token' = $credential.GetNetworkCredential().Password }
$base = 'http://127.0.0.1:8765/api/v1/computer-models'
$sourcePath = Read-Host 'Full path to your downloaded authored.dsl'
$request = @{
    documentId = 'learning-desktop.dsl'
    documentVersion = 1
    source = Get-Content -LiteralPath $sourcePath -Raw -Encoding UTF8
    computer = 'LearningDesktop'
    modelId = 'learning-desktop'
    modelVersion = 1
    catalogId = 'real-json'
    typeProfileId = 'real-types'
    completionProfileId = $null
    mode = 'draft'
    selections = @{ MemoryChoice = @('Standard16') }
}
$body = [Text.Encoding]::UTF8.GetBytes(($request | ConvertTo-Json -Depth 50))
$published = Invoke-RestMethod "$base/publish" -Method Post -Headers $headers `
    -ContentType 'application/json; charset=utf-8' -Body $body
$published | Select-Object id, version, name, catalogRevision
```

To use the supplied example without downloading it, set `$sourcePath` to
`C:\Users\IAN\Documents\ComputerHardwareDSL\ide\examples\learning-desktop.dsl`.

Expected ID is learning-desktop, version 1, name LearningDesktop. Publication
validates the nominated Standard16 selection. It does not test all possible
combinations automatically; that is why you checked every option above.

The saved publication lives at:

```text
C:\Users\IAN\Documents\ComputerHardwareDSL\data\published_models\learning-desktop\v1\
```

It contains a pinned source/catalog/profile snapshot. The website reads this
version; it does not read unsaved browser edits or the live Mongo collection.
Do not edit that directory manually. A 409 on repeat publication means version 1
already exists: use modelVersion 2 for the revised release.

## 10. Connect the website to your publication

In terminal B, run:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL\integrations\Jastax-Technologies-DSL
$secureToken = Read-Host 'Paste the current IDE server token' -AsSecureString
$credential = [System.Management.Automation.PSCredential]::new('local', $secureToken)
$env:DSL_TOKEN = $credential.GetNetworkCredential().Password
$env:DSL_BASE_URL = 'http://127.0.0.1:8765'
$env:DSL_MODEL_ID = 'learning-desktop'
$env:DSL_MODEL_VERSION = '1'
npm.cmd run dev
```

Use the ID/version from the publication success message. For example, change
`learning-desktop` above to `idaxan-computer` if that is what you published.

If the website is already running, stop its own terminal with Ctrl+C first. Use
the local address printed by Vite; normally `http://127.0.0.1:5173/build/desktop`.

Refresh the page. Expect LearningDesktop with MemoryChoice and Basic8, Standard16,
Expanded32 options. Choose an option and click **Validate configuration**. Changes
clear the previous result until you validate again.

At `http://127.0.0.1:5173/api/configurator/model`, JSON should report learning-desktop
and version 1. This verifies that the website is serving your saved model rather
than demo-desktop. Direct Python API requests require the token header; opening
its URL in a normal browser tab gives IDE_UNAUTHORIZED.

The server-side website adapter holds DSL_TOKEN privately. Never rename it to a
VITE_* variable or put it in frontend JavaScript. If the Python server restarts
with a new generated token, update DSL_TOKEN and restart the website server.

Website prices, images and cart remain demo commerce features. Do not interpret a
displayed price as a quote for these products. The laptop page is still separate.
This workflow publishes locally; it does not deploy a public internet store.

## 11. Make the next version

Open your saved project, edit, Apply, and validate all three options again. Save
the project and export new DSL. Repeat publication with modelVersion 2, then set
DSL_MODEL_VERSION to '2' and restart Vite. Version 1 remains available for rollback.

## Verification

The editable JSON was decoded by the current project loader and generated the
supplied DSL through the actual authoring module. The tutorial test publishes only
to a temporary repository, checks each choice, and checks missing selections and
an intentionally failed socket rule. Actual test results are recorded in
[the validation-feedback implementation record](IDE_VALIDATION_FEEDBACK.md).

No real publication was created while preparing this guide. You perform the
publication in section 9 when ready. Manufacturer provenance and current catalog
limitations are recorded in `data/real_hardware/README.md`.
