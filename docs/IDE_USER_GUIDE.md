# Hardware Studio — local user guide

**Current GUI review candidate: IDE Step 15, 2026-11-21.**

## Start and stop

Open PowerShell and run:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
.\Start-IDE.cmd
```

The launcher uses the existing `.venv311` environment. If no token is configured,
it prints a fresh session token in this terminal. Open http://127.0.0.1:8765, paste
that token into Local session token, and click Connect. Keep the terminal open.
Ctrl+C stops the server. Save your project/catalog work before stopping or refreshing.
The launcher does not install software, start MongoDB, or open a browser automatically.

The recommended `.cmd` launcher works from PowerShell or Command Prompt without
invoking a PowerShell script. The optional `Start-IDE.ps1` launcher may be blocked
by your execution policy; no policy change is needed. You can also invoke Python
directly:

```powershell
.\.venv311\Scripts\python.exe -m hardware_dsl_ide
```

To check startup prerequisites without starting the server:

```powershell
.\Start-IDE.cmd --check
# Equivalent:
.\.venv311\Scripts\python.exe -m hardware_dsl_ide --check
```

An occupied port means another service is already using 8765. Use the existing IDE,
or stop the old backend with Ctrl+C in its own terminal before restarting for updates.
The launcher never kills that service. A successful preflight is not a Mongo test
or browser acceptance test.

If HARDWARE_DSL_IDE_TOKEN is already set, the launcher uses it and does not print its
value. Use that token to connect. It must contain at least 32 ASCII characters.
To return to a fresh token on each launch, unset it in this terminal:

```powershell
Remove-Item Env:HARDWARE_DSL_IDE_TOKEN -ErrorAction SilentlyContinue
```

This removes an environment variable, not a file. Generated tokens live only in the
server process and your terminal display; do not share screenshots containing them.
Disconnect clears the browser's in-memory token. Restarting with a generated token
requires reconnecting with the new token.

## Workspace pages

Use Computer Builder for drafts, Catalog Manager for reusable product maintenance,
and Validation for profiles, selected options, results and read-only DSL. Active
catalog is shared above the navigation. Switching pages preserves current fields
and drafts in memory; it does not save them to disk. Save project and download
catalog JSON separately before refreshing or closing.

Builder retains catalog/draft/properties columns and stacks them on small screens.
**Apply & review** parses the draft and opens Validation. Finish component forms
first; then select the intended options/profiles and click Validate computer.
Imported .dsl files open Validation; editable project files open Builder.
See the [Step 14 walkthrough](IDE_STEP_14_IMPLEMENTATION.md).

After this update, save work and restart the backend to register the new navigation
asset route, refresh the browser and reconnect with the current session token.

## First computer: add a catalog product

1. Click Author a computer, or Open project for previously saved editable work.
2. Choose real-json in Active catalog; on Validation choose real-types. Use Draft and No profile
   for these partial examples.
3. Expand Browse catalog products, then Load catalog.
4. Choose CPU, search for `7600`, and click Search products.
5. Select the product, inspect its specifications, and enter `MainCPU` as the new
   instance name. Click Add selected product.
6. Apply & review generates/parses DSL. Validate computer checks the selected profiles
   and declared requirements. Save project retains editable work.

Use unique local instance names. A product's ModelRef ID is reusable; its instance
name belongs to this computer. If Add selected product is disabled, select a product
and save/discard pending Component editor changes. Adding hardware does not itself
add compatibility rules. A passed Draft with profile_missing is not a complete build.

## Drag a catalog product

Drag the product card itself from the catalog results to Fixed components (enter
New instance name first) or an expanded configuration option. No separate handle
or prior click is required. Click a card when you want to inspect full details.
Bundle entries start at Quantity 1 with an empty optional prefix. Finish/discard
pending component edits before dragging; Add buttons still work without dragging.

Desktop Builder panels now scroll independently, keeping catalog/draft/properties
in view. Long fixed-component lists scroll inside their area instead of extending
the page. At narrow widths the panels stack. Save current work before refreshing.
See the [Step 15 walkthrough](IDE_STEP_15_IMPLEMENTATION.md).

## Choose the right control

| Task | Control |
|---|---|
| Add a catalog product as fixed hardware | Browse catalog products → Add selected product |
| Put a selected product in an alternative bundle | Add selected catalog product to option |
| Define hardware inline | Component editor → properties |
| Edit the product database | Manage catalog products |
| Resume visual editing | Open project (hardware-dsl-project JSON) |
| View existing DSL source | Open .dsl (read-only visual projection) |
| Preserve editable computer definitions | Save project |
| Export DSL source | Apply & review, then Download DSL |
| Preserve/edit a catalog file | Download reviewed catalog JSON / Open catalog JSON |

Computer project files and catalog JSON files are different formats. Neither embeds
the other. A ModelRef requires the intended catalog to be selected again when reopening.

## Try configurations and rules

Open `ide/examples/configurable.hardware-project.json` for configuration authoring.
Choose real-json/real-types, Apply & review, then select Basic or Upgrade in Validation
setup. Basic materializes three instances; Upgrade materializes five. Selecting
neither or both violates the group's exactly-one selection bounds.

Open `ide/examples/rules.hardware-project.json` for guided rules. Apply, select Basic
and validate: three declared requirements pass. Change the first inline rule's RAM
minimum from 8 GiB to 16 GiB, Apply again, and reselect Basic: that rule fails. Upgrade
passes because its first RAM module has 16 GiB. The rule checks that module, not
total RAM. Required choices are not automatically selected or saved in the project.

Detailed guides: [configuration/bundles](IDE_STEP_10_IMPLEMENTATION.md) and
[guided rules](IDE_STEP_11_IMPLEMENTATION.md). Rulesets run only when applied in
Constraints blocks. Renaming instances/prefixes/rulesets does not rewrite references.

## Maintain your catalog

Select a source catalog, open Catalog Manager and expand Manage catalog products, and Load catalog copy.
Add/edit products and specifications. Review catalog changes validates structure
and, if selected, a type/unit profile. Inspect the summary and exact output before
publishing a new revision name. Select managed-json-your-revision afterward and
reload the normal picker. Existing snapshots stay intact.

Download reviewed catalog JSON creates a portable file; keep it for reopening.
Publish creates a persistent local file in `data/ide/managed_catalogs/` with the
default backend configuration. A browser download request is not confirmation that
the file was retained: check Downloads before closing.

For Mongo, start your existing MongoDB service separately and set this before launching:

```powershell
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://127.0.0.1:27017'
.\Start-IDE.cmd
```

real-mongo uses the previously imported real snapshot. For a new managed revision,
publish JSON first and use the button naming that revision to copy it to MongoDB.
Select its managed-mongo alias afterward. A listed alias may not yet have a Mongo
snapshot; JSON remains usable if Mongo is unavailable. See [catalog management](IDE_STEP_12_IMPLEMENTATION.md).

## Common problems

| Symptom | What to do |
|---|---|
| Running scripts is disabled / PSSecurityException | Use `.\Start-IDE.cmd` or the direct Python command above |
| Port 8765 is in use | Use the current IDE or stop its own terminal before restarting |
| Unauthorized / connection failed | Reconnect using the active server's token, not an older generated token |
| RESOURCE/IDE_BUSY | Wait for the current operation to finish; one request runs at a time |
| IDE_RESOURCE_UNAVAILABLE | Check the chosen catalog/profile; use JSON if Mongo is unavailable |
| IDE_SNAPSHOT_CHANGED | Preserve edits, reload the baseline/picker and review changes again |
| IDE_CATALOG_TYPE_ERRORS | Inspect product IDs/codes, correct values or choose an appropriate profile |
| Revision already exists | Publish a new revision name; existing content is not overwritten |
| Save/Apply fails on a new option or rule | Complete blank entries or remove them; incomplete drafts cannot be saved |
| Validation fails after Apply | Reselect configuration options and inspect diagnostics/requirements |
| ModelRef cannot resolve | Select the catalog containing that product ID |

The project expects a full source checkout. The IDE frontend, example data and
configuration are not bundled into a standalone wheel/desktop installer. The local
launcher checks the existing environment and does not repair or install it. If it
is missing, follow the approved dependency instructions in the project README and
requirements files, requesting dependency installation separately when using Codex.

## Backup and limitations

Keep downloaded computer project files, catalog exports and the managed_catalogs
folder. Source provenance notes are separate; the catalog editor does not update
manufacturer URLs/check dates automatically. Preserve the matching type profiles
and backend configuration without sharing credentials. No Git commit or cloud
backup is performed automatically.

This remains a Windows local application using the bounded parser. It has no
autosave/undo history, full imported-source editing, arbitrary visual expression
editor, profile editor, public hosting or multi-user permissions. Data and profiles
are partial; passing checks is not manufacturer certification. See the
[Step 13 verification record](IDE_STEP_13_VERIFICATION.md) for remaining browser
and live-Mongo release review checks.

### Builder scrolling update

The desktop page is no longer scroll-locked. Scroll within the catalog, draft or
properties panel to reach its content; short windows also allow normal page
scrolling. Scrolling can continue beyond panel boundaries. Save current work and
refresh to load this CSS update; no backend restart is required.

## Published versions and website API

The [API guide](PUBLISHED_MODELS_API.md) describes immutable model publication,
explicit-version loading and selection validation. See [design](PUBLISHED_MODELS_DESIGN.md)
and [test evidence](PUBLISHED_MODELS_VERIFICATION.md). Publishing currently uses
the API, not an IDE button. The saved demo is synthetic. No website deployment
or commerce integration has been performed.

## Sidebar and compact dialogs (current layout)

Use the left sidebar for Builder, Catalog Manager and Validation. Narrow screens
show compact navigation across the top. Computer settings contains name/type;
Component editor or a component's Edit button opens the form in a modal. Close or
Escape retains pending edits; reopen to continue. Save component applies form
changes; Discard component form clears them. A confirmation protects fixed-component
removal. Clicking a catalog card opens a right-side details drawer; close it to
return to the canvas. Direct card dragging still works without opening details.

This supersedes the earlier permanent-properties-column layout. Help is compact;
main fields and diagnostics remain readable. Save work and refresh; no backend
restart needed. See [changes and checks](IDE_SIDEBAR_DIALOG_REFINEMENT.md).
