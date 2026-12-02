Ruleset RealDesktopChecks {
    require MainCPU.Socket == Board.Socket else "CPU socket mismatch"
    require Memory_1.Standards contains Board.RAM_Type else "Memory generation mismatch"
    require Memory_1.FormFactor == Board.RAM_FormFactor else "Memory form factor mismatch"
    require Case.SupportedFormFactors contains Board.FormFactor else "Motherboard does not fit"
    require Cooler.SupportedSockets contains MainCPU.Socket else "Cooler mounting socket mismatch"
    require Cooler.Height <= Case.MaxCoolerHeight else "CPU cooler exceeds case height"
    require Graphics.Length_mm <= Case.MaxGPU_mm else "GPU exceeds case length"
    require Supply.Wattage >= Graphics.RecommendedPSU else "PSU below GPU manufacturer recommendation"
    require Supply.PCIe8PinCableCount >= Graphics.PCIe8PinRequired else "Insufficient PCIe 8-pin power cables"
    require Case.SupportedPSUFormFactors contains Supply.FormFactor else "PSU form factor mismatch"
    require Supply.Length_mm <= Case.MaxPSULength else "PSU exceeds case length"
    require Board.RAMSlots >= 1 else "This single-module example needs one memory slot"
    require Board.PrimaryM2Slots >= 1 else "This example needs the primary M.2 slot"
    require Board.PrimaryM2FormFactors contains SystemDisk.FormFactor else "SSD does not fit primary M.2 slot"
    require SystemDisk.Interface == Board.PrimaryM2Interface else "SSD interface mismatch"
}
Desktop "CompleteDesktop" {
    CPU MainCPU {
        ModelRef: "amd-ryzen-7600"
    }
    Motherboard Board {
        ModelRef: "msi-mag-b650-tomahawk-wifi"
    }
    SSD SystemDisk {
        ModelRef: "samsung-990-pro-1tb"
    }
    GPU Graphics {
        ModelRef: "msi-geforce-rtx-4060-ventus-2x-black-8g-oc"
    }
    PSU Supply {
        ModelRef: "corsair-cp-9020233"
    }
    Chassis Case {
        ModelRef: "fractal-pop-air-rgb-black-tg"
    }
    CPUCooler Cooler {
        ModelRef: "noctua-nh-u12s-redux"
    }
    Config MemoryChoice {
        minSelections: 1
        maxSelections: 1
        Basic8 {
            Components: [
                { ModelRef: "kingston-kvr48u40bs6-8", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
        Standard16 {
            Components: [
                { ModelRef: "kingston-kvr56u46bs8-16", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
        Expanded32 {
            Components: [
                { ModelRef: "kingston-kvr56u46bd8-32", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
    }
    Constraints {
        apply RealDesktopChecks
    }
}
