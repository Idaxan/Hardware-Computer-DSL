# Titan workstation migration (V3)

Source: references/Language Interface.pdf, printed PDF pages 7-9, section
"The User Story & Implementation". Source PDF is unchanged. This is a syntax fixture,
not a complete or validated hardware configuration. Text extraction was checked
against rendered source pages. No catalog IDs or new hardware were fabricated.

| Source location/content | Migrated fixture change | Reason |
|---|---|---|
| p7 PowerSafety, `CPU.TDP + GPU.TDP + 100` | `+ 100 W` | Measured expression offset under approved Phase 3 |
| p7 Chassis MaxGPU_mm 450; PSU Wattage 1000 | Explicit mm and W | Preserve magnitude and make intended measurements explicit |
| pp7-8 Intel_Core_i9_14900K and AMD_Ryzen_9_7950X direct Brand/Socket/TDP | Category CPU + Specifications object | Approved inline option mode; add W to 253/170 |
| p8 Asus_ProArt_Z790 and Gigabyte_X670E_Aorus direct Socket/FormFactor/RAM_Type | Category Motherboard + Specifications | Same values and vocabulary, approved inline mode |
| p8 NVIDIA_RTX_4080_Super and NVIDIA_RTX_4090 direct Length_mm/TDP | Category GPU + Specifications | Add mm to 342/410 and W to 320/450 |
| pp7-8 PriceDelta 0/50, 0/80, 0/700 | Retained outside Specifications | Option pricing metadata, not hardware specification |
| pp8-9 apply and three require checks/messages | Preserved verbatim, aside from whitespace | Preserve compatibility intent without evaluating it |
| Throughout pp7-9 | Formatting/comments condensed, object commas added only inside new Specifications | Source properties remain consecutive declarations |

The Titan example itself does not need component-comma removal. The separate NASA3000
example on p3 has a comma between Socket and FormFactor; negative conformance tests
cover that historical pattern. Do not falsely attribute it to Titan.

No quantities, selection limits or names are invented: defaults and generated instance
naming belong to future materialization. Inline mode avoids unverified ModelRefs. The
fixture has no complete RAM/storage/OS profile and does not prove real-world specs,
catalog correctness, selection validity, compatibility or alias resolution.
