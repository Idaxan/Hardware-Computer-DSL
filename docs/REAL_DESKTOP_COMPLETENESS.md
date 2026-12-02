# Real desktop completeness milestone

2026-11-29 — IMPLEMENTED, AWAITING OWNER REVIEW. Owner authorized this milestone
only. No commit, push, freeze or public deployment.

## Design and acceptance criteria

Use the existing data-driven completion engine without changing the frozen
grammar/AST or core semantics. Add separate catalog/type/completion profiles so
old snapshots and tutorials retain their meaning. A curated reference desktop
requires CPU, motherboard, one or more RAM modules, SSD, discrete GPU, PSU,
chassis and a distinct CPUCooler category. Case fans are not CPU coolers.

Type rules require the fields used by the compatibility rules: absent data fails
instead of defaulting to compatible. An editable reference project applies a
reusable ruleset for sockets, memory generation/form factor, board/case fit,
GPU/cooler/PSU clearance, GPU manufacturer recommended PSU and PCIe power supply
cable availability, and the reference build's one-module/one-SSD slot requirements.

The three memory choices use one module each (8, 16 or 32 GiB), avoiding a false
claim that a single-module rule validates arbitrary bundles. The grammar has no
aggregate instance-count operator; this milestone does not invent one. Completion
checks category minima, not maximum counts or a universal compatibility matrix.

Passing means the selected profile and explicit rules pass. It does not certify
BIOS support, QVL, thermal performance, all connector allocations, full-system
peak/transient power, or arbitrary modifications. A manufacturer recommended PSU
value is not a computed full-system power budget. Rules remain explicitly applied.

Acceptance: all three choices pass complete-mode validation and temporary
publication; removing essential hardware fails; absent required facts fail typing;
incompatible socket/clearance/power/connector facts fail declared rules; existing
profiles and publications remain unchanged. Document source provenance and usage.

## Delivered

- `data/complete_desktop_v1/catalog.json`: ten curated products across eight
  categories, including Noctua NH-U12S redux as CPUCooler. This is a focused
  reference-build catalog, separate from the broader 24-product expansion.
- `types.json`: required facts for the checks below. Missing facts produce
  TYPE_MISSING_PROPERTY. Existing `real-types` is not changed.
- `completion.json`: `real-desktop-v1`, minimum one each of CPU, Motherboard, RAM,
  SSD, GPU, PSU, Chassis and CPUCooler. This particular profile requires discrete
  graphics and SSD storage; it is not a universal definition of every desktop.
- `sources.json`: retained provenance for old facts and dated sources for added
  facts; `README.md` lists use and scope.
- `ide/examples/complete-desktop.hardware-project.json` and `complete-desktop.dsl`:
  editable and generated forms of CompleteDesktop, with RealDesktopChecks applied.
- `data/ide/backend.json`: registers the new catalog, type and completion profiles.
- `tests/ide/test_complete_desktop.py`: positive, negative and publication checks.

## Use in the IDE

For the detailed beginner workflow, see [Complete desktop: build, validate and
publish](COMPLETE_DESKTOP_WALKTHROUGH.md), including manual entry and website commands.

1. Save your open draft. Restart the IDE server and refresh/reconnect so it loads
   the new backend resource registrations.
2. Select Active catalog **complete-desktop-json**.
3. Open project **ide/examples/complete-desktop.hardware-project.json**. This is a
   new example, not an in-place conversion of IdaxanComputer.
4. Apply & review. Select computer **CompleteDesktop**, type/unit profile
   **complete-desktop-types**, mode **Complete**, completion **real-desktop-v1**.
5. Choose exactly one MemoryChoice option and Validate computer. Expected: passed,
   completion satisfied, eight materialized instances, 15 passed requirements.
6. Repeat for Basic8, Standard16 and Expanded32. Each option has ONE module, at
   8, 16 or 32 GiB respectively; Expanded32 is not the older two-module example.
7. Save project for editing. Validate & publish can publish a new ID such as
   `complete-desktop`, version 1, after confirmation. It pins these profiles too.
8. To display it on the website, set DSL_MODEL_ID/DSL_MODEL_VERSION to your newly
   published ID/version and restart the website server. Nothing switches automatically.

The broader catalog lacks some facts this strict profile requires. Do not simply
choose complete-desktop-types for an arbitrary older computer and assume it passes.
To adapt IdaxanComputer, save a copy, choose this new catalog, use the supplied board
and cooler, update RAM options, add/apply RealDesktopChecks with matching instance
names, and validate every choice before publishing a new model version.

## Explicit rule coverage

1. CPU socket equals board socket.
2. Selected memory generation contains the board's RAM generation.
3. Memory form factor matches board memory form factor.
4. Case accepts motherboard form factor.
5. Cooler supports CPU mounting socket.
6. Cooler height is within case allowance.
7. GPU length is within case allowance.
8. PSU rating meets the GPU manufacturer's recommended system PSU rating.
9. PCIe 8-pin cable count covers this single GPU's connector count.
10. Case accepts PSU form factor.
11. PSU length is within case allowance.
12. Board provides a slot for this example's one memory module.
13. Board provides the primary M.2 slot for this example's one SSD.
14. SSD form factor is supported by primary M.2 slot.
15. SSD interface matches that primary slot's modeled interface.

Rules 12/13 use literal one because this reference project has one RAM module and
one SSD. They do not count arbitrary added components. Quantity changes, additional
GPUs/drives/modules and renamed instances require reviewing the rules. Completion
minima alone do not enforce these cardinalities or cause rules to be auto-applied.

## Source and policy notes

New physical facts were checked on 2026-11-29:

- [Noctua cooler](https://www.noctua.at/en/products/nh-u12s-redux/specifications):
  AM4/AM5 support subset and 158 mm total height. No TDP rating is invented from NSPR.
- [Fractal case](https://www.fractal-design.com/products/cases/pop-series/pop-air/pop-air-rgb-black-tg-clear-tint/):
  170 mm cooler/PSU allowances and ATX PSU support; baseline enclosure conditions.
- [MSI GPU](https://www.msi.com/Graphics-Card/GeForce-RTX-4060-VENTUS-2X-BLACK-8G-OC/Specification):
  550 W PSU recommendation and one 8-pin connector. This is not summed system power.
- [Corsair 2021 RM series manual](https://assets.corsair.com/image/upload/corsairmedia/sys_master/productcontent/WW_RM_Series_2021_QSG_Web_AA.pdf):
  RM650 length 160 mm and two PCIe 6+2 cables. Cables, not daisy-chain plug count,
  are counted conservatively; EPS and PCIe are not interchangeable.
- [MSI board](https://www.msi.com/Motherboard/MAG-B650-TOMAHAWK-WIFI/Specification)
  and [datasheet](https://storage-asset.msi.com/datasheet/mb/global/MAG-B650-TOMAHAWK-WIFI.pdf):
  DIMM normalization and the primary M2_1 slot's 22110/2280 PCIe-storage support,
  normalized to the existing NVMe/M.2 naming vocabulary. Other slots are not modeled.

Cooling presence/socket/height is not proof of adequate thermal performance. BIOS
version, cooler mounting revision, memory QVL/rank/speed, secondary slot lane sharing,
GPU width/slot clearance, every connector allocation and full-system power/transients
remain outside these checks. The case's bundled fans are not materialized as separate
instances. No prices, stock, OS, peripherals or checkout readiness are certified.

## Actual verification

Python 3.11:

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_complete_desktop.py tests/ide/test_validation.py tests/ide/test_learning_desktop.py tests/ide/test_expanded_catalog.py -q
```

**53 passed**, zero failures, 14.71 seconds. One existing HTTPX/Starlette
deprecation warning; no dependency changes. New coverage includes all ten catalog
records; three complete choices; removal of each of eight required categories;
six missing-fact cases; ten known-incompatibility cases; and real bounded parser
publication/read-validation through the API in a temporary repository. A missing
cooler publication is rejected and creates no version directory. Older tutorial,
expanded catalog and validation regressions passed in the same run.

No live Mongo mutation or actual website publication was performed. No new visual
UI was introduced; rendered-browser acceptance was not repeated. The remaining
finishing milestones are not part of this implementation. Stop for owner review.
