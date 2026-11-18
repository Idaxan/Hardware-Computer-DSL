// Migrated from Language Interface.pdf, pp. 7-9. Syntax fixture, not a validated build.
Ruleset PowerSafety {
    require PSU.Wattage >= (CPU.TDP + GPU.TDP + 100 W)
        else "Total system power draw exceeds the Power Supply capacity."
}

Desktop "Titan_Workstation_Pro" {
    Chassis Fractal_Meshify_2 {
        Brand: "Fractal"
        SupportedFormFactors: ["ATX", "E-ATX"]
        MaxGPU_mm: 450 mm
    }
    PSU Corsair_RM1000x {
        Brand: "Corsair"
        Wattage: 1000 W
    }
    Config CPU {
        Intel_Core_i9_14900K {
            Category: "CPU"
            Specifications: {Brand: "Intel", Socket: "LGA1700", TDP: 253 W}
            PriceDelta: 0
        }
        AMD_Ryzen_9_7950X {
            Category: "CPU"
            Specifications: {Brand: "AMD", Socket: "AM5", TDP: 170 W}
            PriceDelta: 50
        }
    }
    Config Motherboard {
        Asus_ProArt_Z790 {
            Category: "Motherboard"
            Specifications: {Socket: "LGA1700", FormFactor: "ATX", RAM_Type: "DDR5"}
            PriceDelta: 0
        }
        Gigabyte_X670E_Aorus {
            Category: "Motherboard"
            Specifications: {Socket: "AM5", FormFactor: "E-ATX", RAM_Type: "DDR5"}
            PriceDelta: 80
        }
    }
    Config GPU {
        NVIDIA_RTX_4080_Super {
            Category: "GPU"
            Specifications: {Length_mm: 342 mm, TDP: 320 W}
            PriceDelta: 0
        }
        NVIDIA_RTX_4090 {
            Category: "GPU"
            Specifications: {Length_mm: 410 mm, TDP: 450 W}
            PriceDelta: 700
        }
    }
    Constraints {
        apply PowerSafety
        require GPU.Length_mm <= Chassis.MaxGPU_mm
            else "Graphics card is too large for the Fractal chassis."
        require Chassis.SupportedFormFactors contains Motherboard.FormFactor
            else "Motherboard is too large for this chassis."
        require CPU.Socket == Motherboard.Socket
            else "The selected CPU socket does not match the chosen Motherboard."
    }
}
