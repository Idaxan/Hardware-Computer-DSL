// Synthetic UI walkthrough: selection does not rewrite this source.
Ruleset Budget {
    require CPU.TDP <= 100 W else "Illustrative budget exceeded"
}
Desktop "Options demo" {
    Config __proto__ {
        minSelections: 1
        maxSelections: 1
        SampleCPU {
            ModelRef: "sample-cpu-a6"
        }
    }
    Constraints { apply Budget }
}
