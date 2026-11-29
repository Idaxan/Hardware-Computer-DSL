# IDE Step 12 — catalog management

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

## What is new

**Manage catalog products** provides forms to add/edit/remove products and categories
in a separate draft. Specifications have recursive editors for strings, exact numbers,
Booleans, null, objects and arrays. A quantity shortcut creates the existing
`{value, unit}` object without typing JSON. Unknown nested properties are preserved
until you deliberately edit/remove them; they are not flattened into strings.

You can review the changes, download a portable schema-1 JSON catalog, publish a
new local JSON revision, and copy that published revision to MongoDB. Existing
starter/real catalogs and Mongo revisions are never overwritten by these actions.
Computer projects and catalogs remain separate documents.

## Start the updated IDE

Save your computer project before restarting. Stop the old backend with Ctrl+C in
its own terminal, then run:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
$env:HARDWARE_DSL_IDE_TOKEN = Read-Host 'Private token: at least 32 ASCII characters'
# Needed only for reading/mirroring Mongo catalogs:
$env:HARDWARE_DSL_MONGO_URI = 'mongodb://127.0.0.1:27017'
.\.venv311\Scripts\python.exe -m hardware_dsl_ide
```

Refresh http://127.0.0.1:8765 and connect. With a custom HARDWARE_DSL_IDE_CONFIG,
managed revisions are stored beside that configuration, not in the default folder.

## Edit an existing product

1. In Validation setup choose **real-json** and **real-types**.
2. Expand **Manage catalog products** and click **Load catalog copy**.
3. Choose a product from **Product to edit**. Edit its display name, manufacturer
   or specifications. Keep the product ID for the same product; changing it affects
   ModelRef users. Never reuse an existing ID for a different product.
4. Expand Categories if needed. Changing/removing a category does not rewrite the
   categories of existing products. Correct those references before review.
5. Keep **Catalog review profile** set to real-types. Click **Review catalog changes**.
   The result shows added, removed and changed product IDs, whether categories changed,
   whether types were checked, and the exact JSON that would be published.
6. Check the facts against the manufacturer's specification. The software validates
   data structure and types, not factual accuracy or suitability for your computer.
7. Enter a new revision name such as `my-hardware-v1` and click
   **Publish new JSON revision**. This creates `managed-json-my-hardware-v1`.
8. Select that catalog in Validation setup. In the normal authoring picker, click
   **Load catalog** again. The new/updated products are now available for ModelRef use.

Your original catalog remains selectable. To revise a published catalog later, load
its copy and publish under a new name such as my-hardware-v2. There is no overwrite
or delete endpoint for published revisions. Roll back by selecting the older catalog.

## Add a product without writing JSON

1. Load a catalog copy and click **Add product**.
2. Enter a unique Product id, a display name and an existing category, e.g. CPU.
   Manufacturer is optional; a blank field omits it.
3. In Specifications (keep its root type **object**), click **Add property**.
   Set Property key to Socket, Value type to string, and String value to the
   manufacturer-confirmed socket name. Add CoreCount as a number if confirmed.
4. For a measurement, click **Add quantity property**. Set its outer key to TDP.
   Inside it, keep keys value and unit. Enter the numeric value and a unit such as W.
   Do not relabel a different manufacturer measurement as TDP.
5. For a list such as RAM Standards, add a property, choose array, then add string
   items. Objects and arrays may nest. Changing a node's type clears its previous
   contents after a confirmation prompt. Removing a draft item does not touch the base.
6. Review, inspect the results, then download or publish the new revision.

Numbers stay strings in the editor transport until Python serializes them as JSON
numbers. Do not include a unit in the numeric field: use the quantity object.
Booleans require true/false. Null needs no value. Property names remain case-sensitive.
Blank property keys and undocumented properties may be rejected by a selected profile.

You may add a data-defined category. Select **Schema only (no type/unit check)** if
no profile exists for it. That choice is reported as typeChecked=false; it is not
semantic validation. To validate computers using new categories/properties, a suitable
type/unit profile must be configured separately. This step does not add a profile editor.

## Download and reopen catalog files

After a successful review, **Download reviewed catalog JSON** requests a browser
download named catalog.json. Keep the downloaded file. A requested download does
not prove the browser saved it; check Downloads before closing.

To reopen it, select a configured catalog as the comparison baseline, click
**Open catalog JSON**, and choose the file. The server validates it and returns
the exact values to the forms. Review compares it with that selected baseline.
Malformed imports leave the previous draft intact. This is a catalog schema-1 file,
not a `hardware-dsl-project` computer project. Neither file embeds the other.

Incomplete/invalid drafts cannot be exported or published. Changes invalidate the
review, disabling publish/download until reviewed again. Unsaved catalog edits trigger
the browser's unload warning, independently of unsaved computer-project edits.

## Copy a published revision to MongoDB

After JSON publication, click **Copy my-hardware-v1 to MongoDB** (the label names
the actual published revision). This uses the server-configured real-mongo target.
With the default configuration, the target is `hardware_dsl.catalog_snapshots` and
the revision key is `managed-my-hardware-v1`. No URI or filesystem path comes from
the browser. The URI remains in HARDWARE_DSL_MONGO_URI.

Select **managed-mongo-my-hardware-v1** in Validation setup afterward. The alias is
listed when its JSON revision exists, even before copying; attempting to read an
uncopied/unavailable Mongo revision reports resource unavailable. JSON stays usable.

Copying again verifies identical content. Different existing content at that Mongo
revision produces a conflict and is not overwritten. A network failure may leave
the write outcome unknown; retry the copy to verify the existing content. A Mongo
error never rolls back or deletes the already published JSON revision.

After restarting the IDE, load the managed-json revision copy to re-enable the Mongo
copy action. Catalog edits clear the last-published target until you publish again.

## Storage, review and provenance

Default published files are stored in:
`data/ide/managed_catalogs/<revision>.json`.
The backend discovers them at each catalog request and after restart. Catalog aliases
managed-json-* and managed-mongo-* are reserved and cannot appear in static backend
configuration. The directory is server-selected; revision names cannot select paths.

Publication stages complete UTF-8 bytes in the destination directory and creates an
exclusive hard link for the final filename. This was tested on the local Windows
filesystem; a filesystem without hard-link support fails rather than using an
overwrite fallback. No source/profile files are automatically edited. Do not manually
change published files; use a new revision. Ordinary file backups can preserve them.

Review and publish both validate the current document and source snapshot. A changed
baseline gives IDE_SNAPSHOT_CHANGED: download/preserve your draft before reloading
and reconciling it. Edited content with an old review hash is rejected. This hash
binds the content, not a human approval or a manufacturer certification.

The editor does not automatically update `data/real_hardware/sources.json`. Source
notes for an inherited ID may no longer describe edited properties. Maintain source
URLs, checked dates and interpretation notes in a separate reviewed provenance
document for your revision. Do not treat inherited descriptions as proof of new facts.

## API and limits

All endpoints require the existing local token/origin rules and shared request gate:

| Method/path | Purpose |
|---|---|
| GET /api/v1/catalog-editor/{catalogId} | Load a lossless editor document and baseline snapshot |
| POST /api/v1/catalog-editor/import | Validate a JSON text file and return editable values |
| POST /api/v1/catalog-editor/review | Validate shape, optionally check types, summarize changes |
| POST /api/v1/catalog-editor/publish | Revalidate and create a new JSON revision |
| POST /api/v1/catalog-editor/mirror | Insert or verify a published revision in configured Mongo |

Editor limits: 256 KiB generated JSON and serialized editor representation, 200
products, 100 categories, 16 nested value levels, 10,000 value nodes. Numeric text
is limited to 256 characters and Decimal exponent magnitude 1024. Revisions use
1–64 ASCII letters/digits/hyphens/underscores, starting with a letter/digit; Windows
device names are rejected. These are editor limits, not frozen language changes.
The existing 1 MiB HTTP body cap still applies, including escaped file transport.
Original repository limits and whole-pipeline memory limitations remain unchanged.

New files: catalog_admin.py, catalog-ui.js, focused API/UI tests and Step 12 docs.
Updated: registry discovery, authenticated/static routes, capability metadata, HTML,
CSS, shared UI controls/error details, static tests, README/index/status documents.
Frozen parser/AST/domain/repository code and starter/real source data are unchanged.
No dependency installation, commit or freeze. See [verification](IDE_STEP_12_VERIFICATION.md).
Stop before Step 13 usability/release verification.
