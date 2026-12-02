Ruleset DesktopFinalChecks {
    require MainCPU_1.Socket == Board_1.Socket else "CPU socket mismatch"
    require Memory_1.Standards contains Board_1.RAM_Type else "Memory generation mismatch"
    require Memory_1.FormFactor == Board_1.RAM_FormFactor else "Memory form factor mismatch"
    require Case_1.SupportedFormFactors contains Board_1.FormFactor else "Motherboard does not fit"
    require Cooler_1.SupportedSockets contains MainCPU_1.Socket else "Cooler mounting socket mismatch"
    require Cooler_1.Height <= Case_1.MaxCoolerHeight else "CPU cooler exceeds case height"
    require Graphics_1.Length_mm <= Case_1.MaxGPU_mm else "GPU exceeds case length"
    require Supply_1.Wattage >= Graphics_1.RecommendedPSU else "PSU below GPU manufacturer recommendation"
    require Supply_1.PCIe8PinCableCount >= Graphics_1.PCIe8PinRequired else "Insufficient PCIe 8-pin power cables"
    require Case_1.SupportedPSUFormFactors contains Supply_1.FormFactor else "PSU form factor mismatch"
    require Supply_1.Length_mm <= Case_1.MaxPSULength else "PSU exceeds case length"
    require Board_1.RAMSlots >= 1 else "This single-module example needs one memory slot"
    require Board_1.PrimaryM2Slots >= 1 else "This example needs the primary M.2 slot"
    require Board_1.PrimaryM2FormFactors contains SystemDisk_1.FormFactor else "SSD does not fit primary M.2 slot"
    require SystemDisk_1.Interface == Board_1.PrimaryM2Interface else "SSD interface mismatch"
}
Desktop "Desktop Final" {
    Config ProcessorChoice {
        minSelections: 1
        maxSelections: 1
        Ryzen5_7600 {
            Components: [
                { ModelRef: "amd-ryzen-7600", Quantity: 1, InstancePrefix: "MainCPU" }
            ]
        }
        Ryzen7_7700 {
            Components: [
                { ModelRef: "amd-ryzen-7700", Quantity: 1, InstancePrefix: "MainCPU" }
            ]
        }
        Ryzen9_7900 {
            Components: [
                { ModelRef: "amd-ryzen-7900", Quantity: 1, InstancePrefix: "MainCPU" }
            ]
        }
        Ryzen5_9600X {
            Components: [
                { ModelRef: "amd-ryzen-9600x", Quantity: 1, InstancePrefix: "MainCPU" }
            ]
        }
        Ryzen7_9700X {
            Components: [
                { ModelRef: "amd-ryzen-9700x", Quantity: 1, InstancePrefix: "MainCPU" }
            ]
        }
    }
    Config MotherboardChoice {
        minSelections: 1
        maxSelections: 1
        B650_Tomahawk {
            Components: [
                { ModelRef: "msi-mag-b650-tomahawk-wifi", Quantity: 1, InstancePrefix: "Board" }
            ]
        }
        B650_Pro {
            Components: [
                { ModelRef: "msi-pro-b650-p-wifi", Quantity: 1, InstancePrefix: "Board" }
            ]
        }
        B650_GamingPlus {
            Components: [
                { ModelRef: "msi-b650-gaming-plus-wifi", Quantity: 1, InstancePrefix: "Board" }
            ]
        }
        B650M_Pro {
            Components: [
                { ModelRef: "msi-pro-b650m-a-wifi", Quantity: 1, InstancePrefix: "Board" }
            ]
        }
        B650M_Mortar {
            Components: [
                { ModelRef: "msi-mag-b650m-mortar-wifi", Quantity: 1, InstancePrefix: "Board" }
            ]
        }
    }
    Config MemoryChoice {
        minSelections: 1
        maxSelections: 1
        DDR5_4800_8GiB {
            Components: [
                { ModelRef: "kingston-kvr48u40bs6-8", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
        DDR5_4800_16GiB {
            Components: [
                { ModelRef: "kingston-kvr48u40bs8-16", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
        DDR5_4800_32GiB {
            Components: [
                { ModelRef: "kingston-kvr48u40bd8-32", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
        DDR5_5600_16GiB {
            Components: [
                { ModelRef: "kingston-kvr56u46bs8-16", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
        DDR5_5600_32GiB {
            Components: [
                { ModelRef: "kingston-kvr56u46bd8-32", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
    }
    Config StorageChoice {
        minSelections: 1
        maxSelections: 1
        Samsung990_1TB {
            Components: [
                { ModelRef: "samsung-990-pro-1tb", Quantity: 1, InstancePrefix: "SystemDisk" }
            ]
        }
        Samsung990_2TB {
            Components: [
                { ModelRef: "samsung-990-pro-2tb", Quantity: 1, InstancePrefix: "SystemDisk" }
            ]
        }
        Samsung990_4TB {
            Components: [
                { ModelRef: "samsung-990-pro-4tb", Quantity: 1, InstancePrefix: "SystemDisk" }
            ]
        }
        Samsung980_1TB {
            Components: [
                { ModelRef: "samsung-980-pro-1tb", Quantity: 1, InstancePrefix: "SystemDisk" }
            ]
        }
        Samsung980_2TB {
            Components: [
                { ModelRef: "samsung-980-pro-2tb", Quantity: 1, InstancePrefix: "SystemDisk" }
            ]
        }
    }
    Config GraphicsChoice {
        minSelections: 1
        maxSelections: 1
        RTX4060_8GiB {
            Components: [
                { ModelRef: "msi-geforce-rtx-4060-ventus-2x-black-8g-oc", Quantity: 1, InstancePrefix: "Graphics" }
            ]
        }
        RTX4060Ti_8GiB {
            Components: [
                { ModelRef: "msi-geforce-rtx-4060-ti-ventus-2x-black-8g-oc", Quantity: 1, InstancePrefix: "Graphics" }
            ]
        }
        RTX3060_12GiB {
            Components: [
                { ModelRef: "msi-geforce-rtx-3060-ventus-2x-12g-oc", Quantity: 1, InstancePrefix: "Graphics" }
            ]
        }
        RX6600_8GiB {
            Components: [
                { ModelRef: "msi-radeon-rx-6600-mech-2x-8g", Quantity: 1, InstancePrefix: "Graphics" }
            ]
        }
        RX6650XT_8GiB {
            Components: [
                { ModelRef: "msi-radeon-rx-6650-xt-mech-2x-8g-oc", Quantity: 1, InstancePrefix: "Graphics" }
            ]
        }
    }
    Config PowerSupplyChoice {
        minSelections: 1
        maxSelections: 1
        RM650 {
            Components: [
                { ModelRef: "corsair-cp-9020233", Quantity: 1, InstancePrefix: "Supply" }
            ]
        }
        RM750 {
            Components: [
                { ModelRef: "corsair-cp-9020234", Quantity: 1, InstancePrefix: "Supply" }
            ]
        }
        RM850 {
            Components: [
                { ModelRef: "corsair-cp-9020235", Quantity: 1, InstancePrefix: "Supply" }
            ]
        }
        RM650x {
            Components: [
                { ModelRef: "corsair-cp-9020198", Quantity: 1, InstancePrefix: "Supply" }
            ]
        }
        RM750e {
            Components: [
                { ModelRef: "corsair-cp-9020262", Quantity: 1, InstancePrefix: "Supply" }
            ]
        }
    }
    Config CaseChoice {
        minSelections: 1
        maxSelections: 1
        PopAir {
            Components: [
                { ModelRef: "fractal-pop-air-rgb-black-tg", Quantity: 1, InstancePrefix: "Case" }
            ]
        }
        PopMiniAir {
            Components: [
                { ModelRef: "fractal-pop-mini-air-rgb-black-tg", Quantity: 1, InstancePrefix: "Case" }
            ]
        }
        PopXLAir {
            Components: [
                { ModelRef: "fractal-pop-xl-air-rgb-black-tg", Quantity: 1, InstancePrefix: "Case" }
            ]
        }
        Meshify2Compact {
            Components: [
                { ModelRef: "fractal-meshify-2-compact-black-dark-tg", Quantity: 1, InstancePrefix: "Case" }
            ]
        }
        Meshify2 {
            Components: [
                { ModelRef: "fractal-meshify-2-black-light-tg", Quantity: 1, InstancePrefix: "Case" }
            ]
        }
    }
    Config CoolerChoice {
        minSelections: 1
        maxSelections: 1
        NH_U12S_Redux {
            Components: [
                { ModelRef: "noctua-nh-u12s-redux", Quantity: 1, InstancePrefix: "Cooler" }
            ]
        }
        NH_U12S {
            Components: [
                { ModelRef: "noctua-nh-u12s", Quantity: 1, InstancePrefix: "Cooler" }
            ]
        }
        NH_U12A {
            Components: [
                { ModelRef: "noctua-nh-u12a", Quantity: 1, InstancePrefix: "Cooler" }
            ]
        }
        NH_D15 {
            Components: [
                { ModelRef: "noctua-nh-d15", Quantity: 1, InstancePrefix: "Cooler" }
            ]
        }
        NH_D15S {
            Components: [
                { ModelRef: "noctua-nh-d15s", Quantity: 1, InstancePrefix: "Cooler" }
            ]
        }
    }
    Constraints {
        apply DesktopFinalChecks
    }
}
