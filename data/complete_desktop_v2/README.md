# Complete desktop catalog v2

2026-11-29. Forty products: five each in CPU, Motherboard, RAM, SSD, GPU, PSU,
Chassis and CPUCooler. The owner authorized the expansion and local Mongo copy.

## Files and active resources

- `catalog.json`: product facts in the existing repository format.
- `sources.json`: manufacturer URLs, checked date, field coverage and normalization
  or installation assumptions for every record.
- `types.json`: unchanged strict CompleteDesktop schema, copied from v1.
- `completion.json`: unchanged `real-desktop-v1` minimum-hardware policy.
- `PRODUCTS.md`: all 40 product IDs and their recorded specifications.

The IDE aliases `complete-desktop-json` and `complete-desktop-mongo` both use
revision `complete-desktop-v2`. These are the only active catalog choices.
`complete-desktop-types` and `real-desktop-v1` remain the profile names; catalog
revision and completion-policy version are different concepts.

Mongo uses local `hardware_dsl.catalog_snapshots`, `_id: complete-desktop-v2`.
It stores one immutable catalog snapshot with all 40 records, not 40 independent
mutable Mongo documents. The catalog repository exposes the individual products.
The seed script inserts and verifies readback; an existing unequal revision causes
an error rather than replacement. JSON is authoritative for this revision.

## Data decisions

The current scope is AM5/DDR5 desktop hardware, single DIMMs, bare M.2 NVMe drives,
GPUs with conventional PCIe 8-pin power, and air CPU coolers. Five products per
category are choices, not a claim that every combination is compatible or that
the catalog includes every hardware category the DSL can express.

All required properties are populated and type checked. CPU records also include
core count, architecture, default TDP and integrated-graphics presence. RAM and
VRAM use GiB; SSD advertised decimal capacity uses GB. Memory transfer rate is
not mislabeled as MHz. Exact model/SKU and variant names distinguish revisions.

Case forms use the established `ATX`, `MicroATX` and `MiniITX` spellings. E-ATX is
omitted from the supported subset where width conditions cannot be expressed.
Meshify 2 uses the conservative 315 mm storage-layout GPU allowance. Meshify 2
Compact uses a 165 mm PSU limit with HDD cage/front fan. Pop Mini Air needs a
MicroATX/MiniITX board and PSU no longer than 150 mm; CP-9020262 is 140 mm.

PSU PCIe counts refer to separate 6+2 cable runs, not all daisy-chain plugs. No
16-pin GPU is included. The RM750e's additional 16-pin cable is outside this
profile. CPU TDP and GPU-recommended PSU are not a full-system power calculation.

Noctua socket lists are an AM5/AM4 subset. Heights use the current manufacturer's
with-fans specification, including 168 mm for NH-D15. Fan repositioning for RAM
can change height; mounting revision, interference and thermal capacity are not
established by these rules.

The original starter's product IDs and original specification values remain
usable. V1 files and saved publications remain intact and are not active catalog
choices. Publishing a new model is required to expose new options on the website.

See [the new user guide](../../docs/DESKTOP_CATALOG_V2_GUIDE.md) and
[implementation/verification](../../docs/DESKTOP_CATALOG_V2_VERIFICATION.md).
