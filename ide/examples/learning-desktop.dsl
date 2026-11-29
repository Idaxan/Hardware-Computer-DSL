Ruleset DesktopChecks {
    require MainCPU.Socket == Board.Socket else "CPU and motherboard sockets must match"
    require Memory_1.Standards contains Board.RAM_Type else "First memory module generation must match the motherboard"
    require Graphics.Length_mm <= Case.MaxGPU_mm else "GPU exceeds baseline case clearance"
    require Memory_1.Capacity >= 8 GiB else "First memory module must have at least 8 GiB"
}
Desktop "LearningDesktop" {
    CPU MainCPU {
        ModelRef: "amd-ryzen-7600"
    }
    Motherboard Board {
        ModelRef: "msi-pro-b650-p-wifi"
    }
    SSD SystemDisk {
        ModelRef: "samsung-990-pro-1tb"
    }
    HDD ArchiveDisk {
        ModelRef: "seagate-st1000dm010"
    }
    GPU Graphics {
        ModelRef: "msi-geforce-rtx-4060-ventus-2x-black-8g-oc"
    }
    Fan CaseFan {
        ModelRef: "noctua-nf-a12x25-pwm"
    }
    PSU Supply {
        ModelRef: "corsair-cp-9020233"
    }
    Chassis Case {
        ModelRef: "fractal-pop-air-rgb-black-tg"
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
                { ModelRef: "kingston-kvr48u40bs8-16", Quantity: 1, InstancePrefix: "Memory" }
            ]
        }
        Expanded32 {
            Components: [
                { ModelRef: "kingston-kvr48u40bs8-16", Quantity: 2, InstancePrefix: "Memory" }
            ]
        }
    }
    Constraints {
        apply DesktopChecks
    }
}
