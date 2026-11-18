# Step 4.2 — Runtime, lexical and resource follow-up

**Status: IMPLEMENTED — AWAITING INDEPENDENT REVIEW AND APPROVAL**

Step 4.2 remains unfrozen. Step 4.3 has not begun. This follow-up verifies the
user-provided Python 3.11 environment and extends review evidence; it does not
change the production parser, frozen grammar or AST contracts.

## Correctness and runtime verification

| Check | Observed result |
|---|---|
| Python 3.11 environment | Python 3.11.9, .venv311 |
| Original suite on 3.11.9 | 382 passed in 1.90s |
| Expanded suite on 3.11.9 | **398 passed in 1.81s; zero failures/skips** |
| Expanded suite on 3.15.2 | **398 passed in 1.78s; zero failures/skips** |
| Python 3.11 dependency check | No broken requirements found |
| Lark / pytest / setuptools | 1.3.1 / 9.0.2 / 80.9.0 |
| Frozen integrity | All 12 recorded hashes match; all 20 production source/resource files match the previous Step 4.2 review ZIP |

The user installed Python 3.11; no interpreter or dependencies were installed by the
assistant during this follow-up. Actual 3.11 execution is now verified for this
Windows/interpreter/dependency combination, not every 3.11 patch/platform combination.

tests/lexer/test_review_edges.py adds 16 cases: keyword prefixes and unit-named
properties across six trivia variants; backslash/quote/NUL/high Unicode escape
boundaries; malformed comment/string/number input; first-error ordering; and
nonnested comment termination. All passed without production changes. These tests
supplement the earlier V1/V2/precedence/span checks, not replace independent review
or establish exhaustive lexical correctness. Existing Step 4.1 tests remain unchanged.

## Resource probe method

The stdlib-only benchmarks/step42_resources.py runs 48 fresh worker subprocesses:
eight input families, three sizes, cold and warm mode. One sample per combination.
Cold parse timing includes parser construction; warm parse timing follows construction
and an empty parse. Neither includes Python startup/imports/input generation; total
worker wall time is recorded separately. Windows peak working set includes the
entire worker process, not merely Python allocations or AST storage.

The corrected monitor follows the worker's own PID, rather than the Windows venv
redirector PID, and checks memory every 50 ms. A 30-second whole-worker timeout and
512 MiB peak-memory threshold are exploratory guardrails, not DSL validity rules or
approved production limits. Sampled limits can overshoot. No process-global recursion
or integer limits, AST contracts or parsing strategy were changed.

Primary evidence: benchmarks/results/python311_guarded.json. All 48 probes finished:
**32 successful parses, 12 expected syntax errors, four memory-threshold terminations;
zero unexpected crashes and zero timeouts**. Thus 44/48 completed with their expected
parse/rejection result; four could not finish within the memory guardrail. These are
resource observations, separate from the 398 passing pytest items.

## Measurements

Times below are cold/warm parse seconds for completed samples. Memory is peak worker
working set in MiB, rounded. Stopped samples use total worker wall time instead.

| Input | Cold / warm time | Peak MiB | Outcome |
|---|---:|---:|---|
| 1,000 components | 1.217 / 1.263 s | 73.3 / 73.3 | Parsed |
| 10,000 components | stopped at 11.597 / 12.399 s wall | 512.7 / 513.4 sampled | Memory threshold |
| 1,000 array elements | 0.483 / 0.337 s | 50.7 / 50.8 | Parsed |
| 10,000 array elements | stopped at 5.957 / 7.405 s wall | 520.9 / 512.3 sampled | Memory threshold |
| 300 nested arrays | 0.134 / 0.085 s | 31.2 / 31.3 | Parsed |
| 300 parentheses | 0.349 / 0.415 s | 36.4 / 36.5 | Parsed |
| 1,000,000-character comment | 0.312 / 0.214 s | 177.2 / 177.2 | Parsed |
| 1,000,000-character string | 0.870 / 0.878 s | 484.0 / 484.0 | Parsed, near guardrail |
| 10,000 components, missing model delimiter | 7.128 / 7.036 s | 354.1 / 354.0 | Expected syntax error |
| 1,000,000-character unterminated comment | 0.189 / 0.141 s | 147.7 / 147.6 | Expected lexical error |

These single samples are machine/load dependent, not statistically stable performance
claims. Cold and warm timing differences alone should not be treated as meaningful
without repetitions. No capacity limit is inferred from a single passing size.

## Preliminary harness correction

benchmarks/results/python311.json is marked PRELIMINARY and superseded. Its monitor
initially observed the Windows venv launcher rather than the actual interpreter.
Worker-reported peaks showed why this was inadequate: one 10,000-component sample
completed around 18.07s with about 907.7 MiB peak memory. That run's claimed 512 MiB
enforcement was not reliable. The preliminary run also recorded a timeout and was
not a clean benchmark acceptance run. Do not mix its counts/timings with the corrected
run. The final harness records both launcher and worker identities and terminates
the actual worker. The corrected run demonstrated four memory-threshold stops.

## Assessment and decisions before freezing

The Python 3.11 compatibility gap is closed for the tested setup, and additional
lexical review found no behavior requiring parser changes. The implementation remains
a reasonable syntax-layer review candidate for modest inputs.

Large-input capacity is still a material concern. Broad structures and long tokens
can consume substantial memory. Measurements do not identify the precise allocation
source: profile Lark's chart/forest, repetition processing, regex matching and AST
construction separately before choosing an optimization. Do not blame any one stage
or switch to LALR without evidence and the existing approval process.

Recommended next decision: define intended maximum source/token sizes and an acceptable
latency/memory budget. Then either approve operational limits at the caller boundary
(reported as resource limits, never syntax errors), or authorize targeted profiling and
optimization that retains the approved grammar/AST/lexical profile. If 10,000-element
inputs are a requirement under 512 MiB, this implementation currently does not meet it.

No production resource policy is imposed by this follow-up. No exhaustive fuzzing,
formal grammar-equivalence proof or statistical benchmark campaign was performed.
Independent review, owner approval and any freeze decision remain outstanding.

## Files and reproduction

Added benchmarks/step42_resources.py, benchmarks/README.md, raw result JSON files,
tests/lexer/test_review_edges.py and this report. Updated Step 4.2 verification,
implementation and Phase 4 planning documentation. .gitignore now excludes the 3.11
environment and local build/PDF-render artifacts. Production source is unchanged.

```powershell
.\.venv311\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q
.\.venv311\Scripts\python.exe benchmarks/step42_resources.py --output benchmarks/results/python311_guarded.json
```

The benchmark command replaces its output file. Results and harness are included in
the refreshed step_4_2_review.zip; environments, build outputs and caches are excluded.
The previous ZIP is retained locally in .review-build/step_4_2_review_before_runtime.zip.
No commit was created. Stop for review; do not begin Step 4.3.
