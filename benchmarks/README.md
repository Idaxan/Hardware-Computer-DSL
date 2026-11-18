# Step 4.2 resource probes

Run from the project root with an already installed project environment:

```powershell
.\.venv311\Scripts\python.exe benchmarks/step42_resources.py --output benchmarks/results/python311_guarded.json
```

No dependencies beyond the standard library and the installed DSL package are added.
Each of 8 input families has 3 sizes and cold/warm modes: 48 separate subprocesses,
one sample per combination. Cold time includes parser construction and parsing; warm
time excludes construction and an empty-program warmup. Both exclude interpreter
startup, imports and input construction; worker_wall_seconds includes those costs.

Windows peak working set includes the interpreter, imports, source and parse data. It
is not Python allocation-only memory or memory attributable solely to the parser.
The monitor uses the worker's reported PID, since Windows venv launchers may create
a second process. It checks every 50 ms and terminates the worker at the default
512 MiB peak threshold or 30-second whole-worker timeout. These sampled thresholds
can overshoot; they are benchmark guardrails, not production guarantees. A completed
sample whose self-reported peak exceeds the threshold is also flagged. Non-Windows
runs currently have timeout monitoring but no memory metric/enforcement.

`memory_limit`/`timeout` mean the input exceeded a probe budget, not that it violates
the language. Expected syntax errors are successful rejection observations. No new
language limits, parser algorithm changes or process-global interpreter limits are set.

results/python311_guarded.json is the final corrected run. results/python311.json is
explicitly marked PRELIMINARY: its initial monitor watched the launcher, so its limit
enforcement cannot be relied on. Do not combine the runs or treat the preliminary
results as successful guarded verification. Use docs/STEP_4_2_RUNTIME_RESOURCE_REVIEW.md
for conclusions and remaining review decisions.

These are exploratory single samples, not repeated statistical benchmarks, a formal
complexity proof, or an approved performance/service-level budget. Timing depends on
machine load. Rerunning the command replaces the chosen output JSON.
# Bounded-service follow-up

`step42_bounded.py` measures the actual Windows bounded execution service. Run
serially, after correctness testing, with each installed supported interpreter:

```powershell
.venv311/Scripts/python.exe benchmarks/step42_bounded.py --output benchmarks/results/bounded_python311.json
.venv/Scripts/python.exe benchmarks/step42_bounded.py --output benchmarks/results/bounded_python315.json
```

Each command makes 20 requests per case: ordinary, 1,000 components, a combined
128 KiB/depth-64/16 KiB-string workload, and a late syntax error. It reports
nearest-rank p95, worker/job memory and end-to-end/cleanup timings. These are
representative measurements, not universal Earley complexity guarantees.
The older harness below measures sampled working set and does not enforce an OS
committed-memory ceiling; do not confuse the two kinds of evidence.

