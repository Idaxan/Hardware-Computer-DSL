# Real hardware catalog

Revision: **real-hardware-v1**. Manufacturer sources checked 2026-11-20.

18 products, two per category. This is a partial curated example catalog, not a certified build or shopping recommendation.

Use **real-json** or **real-mongo** with **real-types** in the IDE.
See [the walkthrough](../../docs/IDE_STEP_9_IMPLEMENTATION.md) for setup and examples.

## Sources and field mappings

### AMD Ryzen 5 7600

ID: `amd-ryzen-7600`. Category: CPU.

[Manufacturer source](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-5-7600.html) (checked 2026-11-20).

Recorded fields: Socket, CoreCount, TDP.

TDP is manufacturer default thermal design power, not peak electrical draw. Other CPU properties omitted.

### AMD Ryzen 7 7700

ID: `amd-ryzen-7700`. Category: CPU.

[Manufacturer source](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7700.html) (checked 2026-11-20).

Recorded fields: Socket, CoreCount, TDP.

TDP is manufacturer default thermal design power, not peak electrical draw. Other CPU properties omitted.

### Kingston ValueRAM KVR48U40BS6-8

ID: `kingston-kvr48u40bs6-8`. Category: RAM.

[Manufacturer source](https://www.kingston.com/datasheets/KVR48U40BS6-8.pdf) (checked 2026-11-20).

Recorded fields: Standards, Capacity, FormFactor.

One module, not a kit. Binary capacity from the documented memory organization; marketed GB normalized to GiB. DDR5-4800 transfer rate is not stored as MHz; Frequency omitted.

### Kingston ValueRAM KVR48U40BS8-16

ID: `kingston-kvr48u40bs8-16`. Category: RAM.

[Manufacturer source](https://www.kingston.com/datasheets/KVR48U40BS8-16.pdf) (checked 2026-11-20).

Recorded fields: Standards, Capacity, FormFactor.

One module, not a kit. Binary capacity from the documented memory organization; marketed GB normalized to GiB. DDR5-4800 transfer rate is not stored as MHz; Frequency omitted.

### Samsung 990 PRO 1TB (without heatsink)

ID: `samsung-990-pro-1tb`. Category: SSD.

[Manufacturer source](https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_NVMe_SSD_990_PRO_Datasheet_Rev.1.0_10129514049640.pdf) (checked 2026-11-20).

Recorded fields: Interface, Capacity, FormFactor.

Decimal advertised storage capacity. Interface normalizes PCIe NVMe to NVMe. Bare drive variant; no heatsink dimensions modeled.

### Samsung 990 PRO 2TB (without heatsink)

ID: `samsung-990-pro-2tb`. Category: SSD.

[Manufacturer source](https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_NVMe_SSD_990_PRO_Datasheet_Rev.1.0_10129514049640.pdf) (checked 2026-11-20).

Recorded fields: Interface, Capacity, FormFactor.

Decimal advertised storage capacity. Interface normalizes PCIe NVMe to NVMe. Bare drive variant; no heatsink dimensions modeled.

### Seagate BarraCuda ST1000DM010

ID: `seagate-st1000dm010`. Category: HDD.

[Manufacturer source](https://www.seagate.com/www-content/datasheets/pdfs/3-5-barracudaDS1900-14-2007US-en_US.pdf) (checked 2026-11-20).

Recorded fields: Interface, Capacity, FormFactor.

Decimal capacity; SATA 6Gb/s normalized to SATA. Recording technology and speed omitted.

### Seagate BarraCuda ST2000DM008

ID: `seagate-st2000dm008`. Category: HDD.

[Manufacturer source](https://www.seagate.com/www-content/datasheets/pdfs/3-5-barracudaDS1900-14-2007US-en_US.pdf) (checked 2026-11-20).

Recorded fields: Interface, Capacity, FormFactor.

Decimal capacity; SATA 6Gb/s normalized to SATA. Recording technology and speed omitted.

### MSI GeForce RTX 4060 VENTUS 2X BLACK 8G OC

ID: `msi-geforce-rtx-4060-ventus-2x-black-8g-oc`. Category: GPU.

[Manufacturer source](https://www.msi.com/Graphics-Card/GeForce-RTX-4060-VENTUS-2X-BLACK-8G-OC/Specification) (checked 2026-11-20).

Recorded fields: GPUType, VRAM, Length_mm.

Discrete is a category interpretation of this add-in card. Advertised memory normalized to binary GiB. First card dimension is length. TDP omitted: source specifies power consumption, not TDP; 4060 source also lists 115 W or 120 W. Width, slots, power connectors and clearance conditions are not modeled.

### MSI GeForce RTX 3060 VENTUS 2X 12G OC

ID: `msi-geforce-rtx-3060-ventus-2x-12g-oc`. Category: GPU.

[Manufacturer source](https://www.msi.com/Graphics-Card/GeForce-RTX-3060-VENTUS-2X-12G-OC/Specification) (checked 2026-11-20).

Recorded fields: GPUType, VRAM, Length_mm.

Discrete is a category interpretation of this add-in card. Advertised memory normalized to binary GiB. First card dimension is length. TDP omitted: source specifies power consumption, not TDP; 4060 source also lists 115 W or 120 W. Width, slots, power connectors and clearance conditions are not modeled.

### Noctua NF-A12x25 PWM

ID: `noctua-nf-a12x25-pwm`. Category: Fan.

[Manufacturer source](https://www.noctua.at/en/products/nf-a12x25-pwm/specifications) (checked 2026-11-20).

Recorded fields: Size, Speed, PowerDraw.

12 V PWM variant. Size is nominal square frame width; Speed is maximum without low-noise adapter; PowerDraw is maximum input power. This is a case fan, not a CPU cooler.

### Noctua NF-A14 PWM

ID: `noctua-nf-a14-pwm`. Category: Fan.

[Manufacturer source](https://www.noctua.at/en/products/nf-a14-pwm/specifications) (checked 2026-11-20).

Recorded fields: Size, Speed, PowerDraw.

12 V PWM variant. Size is nominal square frame width; Speed is maximum without low-noise adapter; PowerDraw is maximum input power. This is a case fan, not a CPU cooler.

### MSI PRO B650 P WIFI

ID: `msi-pro-b650-p-wifi`. Category: Motherboard.

[Manufacturer source](https://www.msi.com/Motherboard/PRO-B650-P-WIFI/Specification) (checked 2026-11-20).

Recorded fields: Socket, RAM_Type, RAMSlots.

Only socket, DDR generation and slot count transcribed. BIOS/CPU support lists, QVL, board dimensions and storage lane sharing are not modeled; matching socket alone is insufficient.

### MSI PRO B650M A WIFI

ID: `msi-pro-b650m-a-wifi`. Category: Motherboard.

[Manufacturer source](https://www.msi.com/Motherboard/PRO-B650M-A-WIFI/Specification) (checked 2026-11-20).

Recorded fields: Socket, RAM_Type, RAMSlots.

Only socket, DDR generation and slot count transcribed. BIOS/CPU support lists, QVL, board dimensions and storage lane sharing are not modeled; matching socket alone is insufficient.

### Corsair RM650 (2021, CP-9020233)

ID: `corsair-cp-9020233`. Category: PSU.

[Manufacturer source](https://assets.corsair.com/image/upload/corsairmedia/sys_master/productcontent/WW_RM_Series_2021_QSG_Web_AA.pdf) (checked 2026-11-20).

Recorded fields: Wattage, FormFactor.

2021 RM series, not RMx/RMe. Wattage is total rated output; regional cable suffix not modeled. Connector count and PSU length omitted.

### Corsair RM750 (2021, CP-9020234)

ID: `corsair-cp-9020234`. Category: PSU.

[Manufacturer source](https://assets.corsair.com/image/upload/corsairmedia/sys_master/productcontent/WW_RM_Series_2021_QSG_Web_AA.pdf) (checked 2026-11-20).

Recorded fields: Wattage, FormFactor.

2021 RM series, not RMx/RMe. Wattage is total rated output; regional cable suffix not modeled. Connector count and PSU length omitted.

### Fractal Design Pop Air RGB Black TG Clear Tint

ID: `fractal-pop-air-rgb-black-tg`. Category: Chassis.

[Manufacturer source](https://www.fractal-design.com/products/cases/pop-series/pop-air/pop-air-rgb-black-tg-clear-tint/) (checked 2026-11-20).

Recorded fields: SupportedFormFactors, MaxGPU_mm.

Form-factor spelling normalized. GPU maximum is listed baseline clearance, not a guarantee with radiators/other obstructions. PSU/cooler/fan clearance and included fans are not materialized.

### Fractal Design Pop Mini Air RGB Black TG Clear Tint

ID: `fractal-pop-mini-air-rgb-black-tg`. Category: Chassis.

[Manufacturer source](https://www.fractal-design.com/products/cases/pop-series/pop-mini-air/pop-mini-air-rgb-black-tg-clear-tint/) (checked 2026-11-20).

Recorded fields: SupportedFormFactors, MaxGPU_mm.

Form-factor spelling normalized. GPU maximum is listed baseline clearance, not a guarantee with radiators/other obstructions. PSU/cooler/fan clearance and included fans are not materialized.
