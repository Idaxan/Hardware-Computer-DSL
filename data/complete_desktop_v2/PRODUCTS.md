# Complete desktop v2: product reference

40 records, five in each category. Manufacturer facts checked 2026-11-29.

These are the facts represented by the current profile, not exhaustive hardware
specifications or a promise that all combinations are compatible. Exact IDs are
case sensitive. For step-by-step use see [the guide](../../docs/DESKTOP_CATALOG_V2_GUIDE.md).

## CPU

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| AMD Ryzen 5 7600<br>`amd-ryzen-7600` | Socket: AM5; CoreCount: 6; Architecture: Zen 4; TDP: 65 W; IntegratedGraphics: true | [Source 1](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-5-7600.html) |
| AMD Ryzen 7 7700<br>`amd-ryzen-7700` | Socket: AM5; CoreCount: 8; Architecture: Zen 4; TDP: 65 W; IntegratedGraphics: true | [Source 1](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7700.html) |
| AMD Ryzen 9 7900<br>`amd-ryzen-7900` | Socket: AM5; CoreCount: 12; Architecture: Zen 4; TDP: 65 W; IntegratedGraphics: true | [Source 1](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-9-7900.html) |
| AMD Ryzen 5 9600X<br>`amd-ryzen-9600x` | Socket: AM5; CoreCount: 6; Architecture: Zen 5; TDP: 65 W; IntegratedGraphics: true | [Source 1](https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-5-9600x.html) |
| AMD Ryzen 7 9700X<br>`amd-ryzen-9700x` | Socket: AM5; CoreCount: 8; Architecture: Zen 5; TDP: 65 W; IntegratedGraphics: true | [Source 1](https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-7-9700x.html) |

Conditions:

- Default manufacturer TDP, not peak electrical draw. IntegratedGraphics=true from Radeon graphics specification. Socket match does not verify installed BIOS, cooling performance or memory speed.

## Motherboard

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| MSI MAG B650 TOMAHAWK WIFI<br>`msi-mag-b650-tomahawk-wifi` | Socket: AM5; RAM_Type: DDR5; RAMSlots: 4; FormFactor: ATX; RAM_FormFactor: DIMM; PrimaryM2FormFactors: M.2-22110, M.2-2280; PrimaryM2Interface: NVMe; PrimaryM2Slots: 1 | [Source 1](https://www.msi.com/Motherboard/MAG-B650-TOMAHAWK-WIFI/Specification) |
| MSI PRO B650 P WIFI<br>`msi-pro-b650-p-wifi` | Socket: AM5; RAM_Type: DDR5; RAMSlots: 4; FormFactor: ATX; RAM_FormFactor: DIMM; PrimaryM2FormFactors: M.2-22110, M.2-2280; PrimaryM2Interface: NVMe; PrimaryM2Slots: 1 | [Source 1](https://www.msi.com/Motherboard/PRO-B650-P-WIFI/Specification) |
| MSI B650 GAMING PLUS WIFI<br>`msi-b650-gaming-plus-wifi` | Socket: AM5; RAM_Type: DDR5; RAMSlots: 4; FormFactor: ATX; RAM_FormFactor: DIMM; PrimaryM2FormFactors: M.2-22110, M.2-2280; PrimaryM2Interface: NVMe; PrimaryM2Slots: 1 | [Source 1](https://www.msi.com/Motherboard/B650-GAMING-PLUS-WIFI/Specification) |
| MSI PRO B650M A WIFI<br>`msi-pro-b650m-a-wifi` | Socket: AM5; RAM_Type: DDR5; RAMSlots: 4; FormFactor: MicroATX; RAM_FormFactor: DIMM; PrimaryM2FormFactors: M.2-2280, M.2-2260; PrimaryM2Interface: NVMe; PrimaryM2Slots: 1 | [Source 1](https://www.msi.com/Motherboard/PRO-B650M-A-WIFI/Specification) |
| MSI MAG B650M MORTAR WIFI<br>`msi-mag-b650m-mortar-wifi` | Socket: AM5; RAM_Type: DDR5; RAMSlots: 4; FormFactor: MicroATX; RAM_FormFactor: DIMM; PrimaryM2FormFactors: M.2-2280, M.2-2260; PrimaryM2Interface: NVMe; PrimaryM2Slots: 1 | [Source 1](https://www.msi.com/Motherboard/MAG-B650M-MORTAR-WIFI/Specification) |

Conditions:

- mATX normalized to MicroATX; desktop DDR5 slots normalized to DIMM. Only M2_1 is modeled, not all physical slots. PCIe NVMe normalized to NVMe. BIOS, QVL, memory speed and secondary lane sharing are not verified.

## SSD

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| Samsung 990 PRO 1TB (without heatsink)<br>`samsung-990-pro-1tb` | Interface: NVMe; Capacity: 1000 GB; FormFactor: M.2-2280 | [Source 1](https://download.semiconductor.samsung.com/resources/data-sheet/samsung_nvme_ssd_990_pro_datasheet_rev.2.0.pdf) |
| Samsung 990 PRO 2TB (without heatsink)<br>`samsung-990-pro-2tb` | Interface: NVMe; Capacity: 2000 GB; FormFactor: M.2-2280 | [Source 1](https://download.semiconductor.samsung.com/resources/data-sheet/samsung_nvme_ssd_990_pro_datasheet_rev.2.0.pdf) |
| Samsung 990 PRO 4TB (without heatsink)<br>`samsung-990-pro-4tb` | Interface: NVMe; Capacity: 4000 GB; FormFactor: M.2-2280 | [Source 1](https://download.semiconductor.samsung.com/resources/data-sheet/samsung_nvme_ssd_990_pro_datasheet_rev.2.0.pdf) |
| Samsung 980 PRO 1TB (without heatsink)<br>`samsung-980-pro-1tb` | Interface: NVMe; Capacity: 1000 GB; FormFactor: M.2-2280 | [Source 1](https://download.semiconductor.samsung.com/resources/data-sheet/Samsung-NVMe-SSD-980-PRO-Data-Sheet_Rev.2.1_10129504060695.pdf) |
| Samsung 980 PRO 2TB (without heatsink)<br>`samsung-980-pro-2tb` | Interface: NVMe; Capacity: 2000 GB; FormFactor: M.2-2280 | [Source 1](https://download.semiconductor.samsung.com/resources/data-sheet/Samsung-NVMe-SSD-980-PRO-Data-Sheet_Rev.2.1_10129504060695.pdf) |

Conditions:

- Bare drive variant. Advertised decimal TB normalized to GB. PCIe/NVMe normalized to NVMe. Performance, endurance and firmware health are not validated.

## GPU

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| MSI GeForce RTX 4060 VENTUS 2X BLACK 8G OC<br>`msi-geforce-rtx-4060-ventus-2x-black-8g-oc` | GPUType: discrete; VRAM: 8 GiB; Length_mm: 199 mm; RecommendedPSU: 550 W; PCIe8PinRequired: 1 | [Source 1](https://www.msi.com/Graphics-Card/GeForce-RTX-4060-VENTUS-2X-BLACK-8G-OC/Specification) |
| MSI GeForce RTX 4060 Ti VENTUS 2X BLACK 8G OC<br>`msi-geforce-rtx-4060-ti-ventus-2x-black-8g-oc` | GPUType: discrete; VRAM: 8 GiB; Length_mm: 199 mm; RecommendedPSU: 550 W; PCIe8PinRequired: 1 | [Source 1](https://www.msi.com/Graphics-Card/GeForce-RTX-4060-Ti-VENTUS-2X-BLACK-8G-OC/Specification) |
| MSI GeForce RTX 3060 VENTUS 2X 12G OC<br>`msi-geforce-rtx-3060-ventus-2x-12g-oc` | GPUType: discrete; VRAM: 12 GiB; Length_mm: 235 mm; RecommendedPSU: 550 W; PCIe8PinRequired: 1 | [Source 1](https://www.msi.com/Graphics-Card/GeForce-RTX-3060-VENTUS-2X-12G-OC/Specification) |
| MSI Radeon RX 6600 MECH 2X 8G<br>`msi-radeon-rx-6600-mech-2x-8g` | GPUType: discrete; VRAM: 8 GiB; Length_mm: 235 mm; RecommendedPSU: 500 W; PCIe8PinRequired: 1 | [Source 1](https://www.msi.com/Graphics-Card/Radeon-RX-6600-MECH-2X-8G/Specification) |
| MSI Radeon RX 6650 XT MECH 2X 8G OC<br>`msi-radeon-rx-6650-xt-mech-2x-8g-oc` | GPUType: discrete; VRAM: 8 GiB; Length_mm: 235 mm; RecommendedPSU: 500 W; PCIe8PinRequired: 1 | [Source 1](https://www.msi.com/Graphics-Card/Radeon-RX-6650-XT-MECH-2X-8G-OC/Specification) |

Conditions:

- Discrete inferred from add-in card; VRAM normalized to GiB. First physical dimension is length. PSU recommendation is manufacturer system recommendation, not summed power. Width/slot clearance and full-system power are not modeled. Only conventional PCIe 8-pin connectors are represented.

## PSU

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| Corsair RM650 (2021) - CP-9020233<br>`corsair-cp-9020233` | Wattage: 650 W; FormFactor: ATX; Length_mm: 160 mm; PCIe8PinCableCount: 2 | [Source 1](https://assets.corsair.com/image/upload/corsairmedia/sys_master/productcontent/WW_RM_Series_2021_QSG_Web_AA.pdf) |
| Corsair RM750 (2021) - CP-9020234<br>`corsair-cp-9020234` | Wattage: 750 W; FormFactor: ATX; Length_mm: 160 mm; PCIe8PinCableCount: 2 | [Source 1](https://assets.corsair.com/image/upload/corsairmedia/sys_master/productcontent/WW_RM_Series_2021_QSG_Web_AA.pdf) |
| Corsair RM850 (2021) - CP-9020235<br>`corsair-cp-9020235` | Wattage: 850 W; FormFactor: ATX; Length_mm: 160 mm; PCIe8PinCableCount: 2 | [Source 1](https://assets.corsair.com/image/upload/corsairmedia/sys_master/productcontent/WW_RM_Series_2021_QSG_Web_AA.pdf) |
| Corsair RM650x (2021) - CP-9020198<br>`corsair-cp-9020198` | Wattage: 650 W; FormFactor: ATX; Length_mm: 160 mm; PCIe8PinCableCount: 2 | [Source 1](https://assets.corsair.com/image/upload/corsairmedia/sys_master/productcontent/WW_RMx_Series_2021_QSG_Web_AD.pdf) |
| Corsair RM750e (CP-9020262) - CP-9020262<br>`corsair-cp-9020262` | Wattage: 750 W; FormFactor: ATX; Length_mm: 140 mm; PCIe8PinCableCount: 2 | [Source 1](https://www.corsair.com/us/en/p/psu/cp-9020262-na/rme-series-rm750e-fully-modular-low-noise-atx-power-supply-cp-9020262-na), [Source 2](https://assets.corsair.com/image/upload/v1697839967/documents/psu/49_002690_AA_WW_RMe_Series_Web_QSG_F.pdf) |

Conditions:

- Counts separate PCIe 6+2 cable runs, not daisy-chain plugs; two runs in these exact variants. EPS/CPU cables are not PCIe cables. RM750e 16-pin cable is deliberately outside this profile; no 16-pin GPU compatibility claim. Exact SKU required; no inference from similarly named revisions.

## Chassis

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| Fractal Design Pop Air RGB Black TG Clear Tint<br>`fractal-pop-air-rgb-black-tg` | SupportedFormFactors: ATX, MicroATX, MiniITX; MaxGPU_mm: 405 mm; MaxCoolerHeight: 170 mm; MaxPSULength: 170 mm; SupportedPSUFormFactors: ATX | [Source 1](https://www.fractal-design.com/products/cases/pop-series/pop-air/pop-air-rgb-black-tg-clear-tint/) |
| Fractal Design Pop Mini Air RGB Black TG Clear Tint<br>`fractal-pop-mini-air-rgb-black-tg` | SupportedFormFactors: MicroATX, MiniITX; MaxGPU_mm: 365 mm; MaxCoolerHeight: 170 mm; MaxPSULength: 150 mm; SupportedPSUFormFactors: ATX | [Source 1](https://www.fractal-design.com/products/cases/pop-series/pop-mini-air/pop-mini-air-rgb-black-tg-clear-tint/) |
| Fractal Design Pop XL Air RGB Black TG Clear Tint<br>`fractal-pop-xl-air-rgb-black-tg` | SupportedFormFactors: ATX, MicroATX, MiniITX; MaxGPU_mm: 455 mm; MaxCoolerHeight: 185 mm; MaxPSULength: 205 mm; SupportedPSUFormFactors: ATX | [Source 1](https://www.fractal-design.com/products/cases/pop-series/pop-xl-air/pop-xl-air-rgb-black-tg-clear-tint/) |
| Fractal Design Meshify 2 Compact Black Dark TG<br>`fractal-meshify-2-compact-black-dark-tg` | SupportedFormFactors: ATX, MicroATX, MiniITX; MaxGPU_mm: 341 mm; MaxCoolerHeight: 169 mm; MaxPSULength: 165 mm; SupportedPSUFormFactors: ATX | [Source 1](https://www.fractal-design.com/products/cases/meshify-series/meshify-2-compact/meshify-2-compact-black-dark-tg/), [Source 2](https://assets.fractal-design.com/files/uxzbxy2o/production/957ad6ea3e40c76bf4dbae6baf505bad55f3984d.pdf) |
| Fractal Design Meshify 2 Black Light TG<br>`fractal-meshify-2-black-light-tg` | SupportedFormFactors: ATX, MicroATX, MiniITX; MaxGPU_mm: 315 mm; MaxCoolerHeight: 185 mm; MaxPSULength: 250 mm; SupportedPSUFormFactors: ATX | [Source 1](https://www.fractal-design.com/products/cases/meshify-series/meshify-2/meshify-2-black-light-tg/), [Source 2](https://assets.fractal-design.com/files/uxzbxy2o/production/1b5e72d86317371ecfa754c2f99957b7ae3ce173.pdf) |

Conditions:

- Baseline published clearances; no front radiator or other added obstructions. Micro ATX/Mini ITX normalized to MicroATX/MiniITX.

- Cannot accept ATX motherboard; PSU length limit 150 mm. Baseline published clearances; no added radiator. Micro ATX/Mini ITX normalized to MicroATX/MiniITX.

- Conservative supported-format subset; E-ATX omitted because width conditions are not modeled. No added radiator. Micro ATX/Mini ITX normalized to MicroATX/MiniITX.

- PSU limit 165 mm with HDD cage and front fan, not unrestricted 200 mm. GPU limit with front fan; no radiator. Micro ATX/Mini ITX normalized to MicroATX/MiniITX.

- Conservative STORAGE-layout GPU limit 315 mm, not open-layout marketing maximum. PSU with HDD cage. E-ATX omitted because width conditions are not modeled; no radiator. Micro ATX/Mini ITX normalized to MicroATX/MiniITX.

## RAM

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| Kingston ValueRAM KVR48U40BS6-8<br>`kingston-kvr48u40bs6-8` | Standards: DDR5; Capacity: 8 GiB; FormFactor: DIMM | [Source 1](https://www.kingston.com/datasheets/KVR48U40BS6-8.pdf) |
| Kingston ValueRAM KVR48U40BS8-16<br>`kingston-kvr48u40bs8-16` | Standards: DDR5; Capacity: 16 GiB; FormFactor: DIMM | [Source 1](https://www.kingston.com/datasheets/KVR48U40BS8-16.pdf) |
| Kingston ValueRAM KVR48U40BD8-32<br>`kingston-kvr48u40bd8-32` | Standards: DDR5; Capacity: 32 GiB; FormFactor: DIMM | [Source 1](https://www.kingston.com/datasheets/KVR48U40BD8-32.pdf) |
| Kingston ValueRAM KVR56U46BS8-16<br>`kingston-kvr56u46bs8-16` | Standards: DDR5; Capacity: 16 GiB; FormFactor: DIMM | [Source 1](https://www.kingston.com/datasheets/KVR56U46BS8-16.pdf) |
| Kingston ValueRAM KVR56U46BD8-32<br>`kingston-kvr56u46bd8-32` | Standards: DDR5; Capacity: 32 GiB; FormFactor: DIMM | [Source 1](https://www.kingston.com/datasheets/KVR56U46BD8-32.pdf) |

Conditions:

- One physical 288-pin DIMM, not a kit. Binary memory capacity normalized to GiB. DDR5-4800/5600 transfer rate is not stored as MHz; operating speed, ranks and QVL are outside current rules.

## CPUCooler

| Product / ModelRef | Recorded specifications | Manufacturer evidence |
|---|---|---|
| Noctua NH-U12S redux<br>`noctua-nh-u12s-redux` | SupportedSockets: AM5, AM4; Height: 158 mm | [Source 1](https://www.noctua.at/en/products/nh-u12s-redux/specifications) |
| Noctua NH-U12S<br>`noctua-nh-u12s` | SupportedSockets: AM5, AM4; Height: 158 mm | [Source 1](https://www.noctua.at/en/products/nh-u12s/specifications) |
| Noctua NH-U12A<br>`noctua-nh-u12a` | SupportedSockets: AM5, AM4; Height: 158 mm | [Source 1](https://www.noctua.at/en/products/nh-u12a/specifications) |
| Noctua NH-D15<br>`noctua-nh-d15` | SupportedSockets: AM5, AM4; Height: 168 mm | [Source 1](https://www.noctua.at/en/products/nh-d15/specifications) |
| Noctua NH-D15S<br>`noctua-nh-d15s` | SupportedSockets: AM5, AM4; Height: 160 mm | [Source 1](https://www.noctua.at/en/products/nh-d15s/specifications) |

Conditions:

- AM5/AM4 supported subset; other socket kits not modeled. Uses current published total height with fans, including NH-D15 168 mm. Raising a fan for RAM may change height. NSPR is not converted to TDP; thermal capacity, board/RAM interference and mounting-kit revision require separate checks.

