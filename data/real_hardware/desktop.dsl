// Limited checks only: not a certified complete build.
Desktop "RealDesktop" {
    CPU MainCPU { ModelRef: "amd-ryzen-7600" }
    Motherboard Board { ModelRef: "msi-pro-b650-p-wifi" }
    RAM Memory { ModelRef: "kingston-kvr48u40bs6-8" }
    SSD SystemDisk { ModelRef: "samsung-990-pro-1tb" }
    HDD ArchiveDisk { ModelRef: "seagate-st1000dm010" }
    GPU Graphics { ModelRef: "msi-geforce-rtx-4060-ventus-2x-black-8g-oc" }
    Fan CaseFan { ModelRef: "noctua-nf-a12x25-pwm" }
    PSU Supply { ModelRef: "corsair-cp-9020233" }
    Chassis Case { ModelRef: "fractal-pop-air-rgb-black-tg" }
    Constraints {
        require MainCPU.Socket == Board.Socket else "CPU socket mismatch"
        require Memory.Standards contains Board.RAM_Type else "Memory generation mismatch"
        require Graphics.Length_mm <= Case.MaxGPU_mm else "GPU exceeds baseline case clearance"
    }
}
