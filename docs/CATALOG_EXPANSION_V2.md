# Expanded hardware examples and finishing priorities

2026-11-29 — implemented locally, awaiting owner review; no commit or push performed.

## New revision

`managed-json-real-expanded-v2` contains the original 18 real products unchanged,
plus six additions (24 products total). The existing `real-json`, `real-mongo`,
published computer versions, grammar and AST remain unchanged.

| New product ID | Product | Manufacturer source |
|---|---|---|
| amd-ryzen-9600x | AMD Ryzen 5 9600X | [AMD specifications](https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-5-9600x.html) |
| amd-ryzen-9700x | AMD Ryzen 7 9700X | [AMD specifications](https://shop-us-en.amd.com/amd-ryzen-7-9700x-processor/) |
| kingston-kvr56u46bs8-16 | Kingston ValueRAM 16 GiB DDR5 module | [Kingston datasheet](https://www.kingston.com/datasheets/KVR56U46BS8-16.pdf) |
| kingston-kvr56u46bd8-32 | Kingston ValueRAM 32 GiB DDR5 module | [Kingston datasheet](https://www.kingston.com/datasheets/KVR56U46BD8-32.pdf) |
| msi-mag-b650-tomahawk-wifi | MSI MAG B650 TOMAHAWK WIFI | [MSI specifications](https://www.msi.com/Motherboard/MAG-B650-TOMAHAWK-WIFI/Specification) |
| msi-b650-gaming-plus-wifi | MSI B650 GAMING PLUS WIFI | [MSI specifications](https://www.msi.com/Motherboard/B650-GAMING-PLUS-WIFI/Specification) |

New records were checked against manufacturer pages/datasheets on 2026-11-29.
Original records retain their original verification dates. Field-level provenance
and normalization notes: `data/real_hardware/expansion-v2/sources.json`.

Catalog file: `data/ide/managed_catalogs/real-expanded-v2.json`. Created through the
existing catalog review and insert-only publisher with `real-types`, not by changing
the old revision. The managed-directory Git attribute preserves LF snapshot bytes.

CPU entries record AM5, core count and default TDP. TDP is not peak draw. Both new
CPUs require a separate cooling solution; CPU coolers are not modeled by this batch.
RAM entries are individual DIMMs, not packaged kits. Capacity is normalized to GiB;
5600 MT/s is not recorded as MHz. New boards record socket, DDR generation, slot
count and ATX form factor. Unknown fields remain omitted. BIOS/CPU support, memory
QVL, connectors and lane sharing are not inferred from these few fields.

## Use in the IDE

1. Save open drafts. Disconnect/reconnect to reload catalog choices, or refresh
   and reopen your saved project.
2. Select **managed-json-real-expanded-v2** under Active catalog.
3. Keep **real-types** for type/unit validation.
4. In Builder click **Load catalog**; search any ID above. Catalog Manager can
   also load a copy of this revision.
5. Add products to your model/options, Apply, and validate each intended selection.
6. Publish a new computer version to use changed hardware on the website. Existing
   published versions retain their old snapshots.

No Mongo records were written. To mirror this revision, load its copy in Catalog
Manager and click **Copy real-expanded-v2 to MongoDB**. The paired
`managed-mongo-real-expanded-v2` alias can appear before that copy exists; do not
select it until the copy is verified. For computer publication use the JSON alias.

## Necessary verification

Python 3.11 command:

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_expanded_catalog.py tests/ide/test_real_catalog.py tests/ide/test_validation.py -q
```

**31 passed**, zero failures; one existing HTTPX/Starlette deprecation warning.
Checked all 24 records through catalog review/type validation, original-record
equality, provenance coverage, and eight CPU/board/RAM combinations through the
existing three-rule example. Intentionally reversed socket checks fail. This is
not certification of a complete build, and no live Mongo mirror was tested.

The capability test now permits additional registered catalog aliases while still
requiring all four original built-in catalogs.

## Where the grammar lives

- `grammar/phase3.ebnf`: approved EBNF specification.
- `grammar/phase3.cfg`: approved companion CFG specification.
- `src/hardware_dsl/parser/phase3.lark`: executable production grammar.
- `docs/PHASE3_LANGUAGE_INTERFACE.md`: frozen language specification and meanings.
- `src/hardware_dsl/lexer/`: production lexical rules and property-boundary handling.

Catalog products are data; adding one does not require a grammar change. Adding a
category is also data-driven, but requires an appropriate schema/profile and any
necessary semantic checks. Frozen grammar changes require separate approval.

## Recommended final milestones (proposed, not implemented here)

1. **Usable completeness and compatibility coverage.** Define a reviewed real
   desktop completion profile, add CPU cooler data, and model missing connector,
   slot, clearance and power properties. Pair those with explicit reusable rules.
   Acceptance: each documented valid/invalid case behaves correctly and unknown
   specifications never silently count as compatible. Keep draft limitations visible.
2. **Prevent authoring mistakes.** Offer property/reference pickers and unit choices,
   safer instance naming and exactly-one selection controls. Resolve outstanding
   rendered-browser checks for fields, publication dialogs and responsive layout.
3. **Reliable local startup.** A combined launcher should start/check both services,
   handle session-token handoff privately, and display clear health/catalog errors.
   It should not require users to diagnose terminal environment settings manually.
4. **Finish the website integration.** Add selectable published model/version routes,
   replace the remaining laptop fixture when its model is ready, and connect real
   prices/stock through a separate commerce service. Define hosting and access controls
   before public deployment; the current system remains local.
5. **Release checkpoint.** Run the necessary end-to-end acceptance journey from a
   fresh checkout: catalog -> editable computer -> validation -> publication ->
   website. Review documentation and known limitations, then commit/tag after approval.

Prioritize milestones 1 and 2 before growing to hundreds of products. More records
alone do not make compatibility validation more complete. A larger 60-product
catalog remains a later expansion target; this batch supplies six verified additions.
