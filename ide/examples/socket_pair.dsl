// A focused compatibility example, not a complete computer.
Desktop "SocketPair" {
    CPU Processor { ModelRef: "sample-cpu-a6" }
    Motherboard Board { ModelRef: "sample-motherboard-a-ddr5" }
    Constraints {
        require Processor.Socket == Board.Socket else "Socket mismatch"
    }
}
