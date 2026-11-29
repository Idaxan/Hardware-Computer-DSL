// Synthetic demonstration, not a vendor-approved or fully validated build.
Desktop "Starter" {
    Config Processor {
        minSelections: 1
        maxSelections: 1
        Standard { ModelRef: "sample-cpu-a6" Instance: "MainCPU" }
        IncompatibleDemo { ModelRef: "sample-cpu-b8" Instance: "MainCPU" }
    }
    Motherboard Board { ModelRef: "sample-motherboard-a-ddr5" }
    RAM Memory { ModelRef: "sample-ram-ddr5-32" }
    SSD SystemDisk { ModelRef: "sample-ssd-nvme-1000" }
    HDD ArchiveDisk { ModelRef: "sample-hdd-sata-2000" }
    GPU Graphics { ModelRef: "sample-gpu-standard-12" }
    Fan CaseFan { ModelRef: "sample-fan-120" }
    PSU Supply { ModelRef: "sample-psu-650" }
    Chassis Case { ModelRef: "sample-chassis-tower" }
    Constraints {
        require MainCPU.Socket == Board.Socket else "CPU socket mismatch"
        require Memory.Standards contains Board.RAM_Type else "Memory type mismatch"
        require Memory.FormFactor == Board.RAM_FormFactor else "Memory form factor mismatch"
        require Board.StorageInterfaces contains SystemDisk.Interface else "SSD interface mismatch"
        require Board.StorageInterfaces contains ArchiveDisk.Interface else "HDD interface mismatch"
        require Case.SupportedFormFactors contains Board.FormFactor else "Motherboard does not fit"
        require Graphics.Length_mm <= Case.MaxGPU_mm else "GPU does not fit"
        require Supply.Wattage >= MainCPU.TDP + Graphics.TDP + 100 W else "Insufficient illustrative power budget"
    }
}
