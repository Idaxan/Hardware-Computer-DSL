# Step 4.2 - Bounded execution verification

**Status: COMPLETE AND APPROVED - see STEP_4_2_APPROVAL_RECORD.md**

This report covers the approved execution extension, not Step 4.3. Step 4.2 is
not frozen. The source grammar, AST contracts and historical prototype are unchanged.

## Correctness and installed-package evidence

The pre-existing suite contains 398 tests. The new `tests/execution/` modules cover
preflight boundaries, flat AST and diagnostic schemas, supervisor fault injection,
and real Windows job behavior. The original 21-case prototype is unchanged and
remains a regression reference, not evidence for the execution backend.

| Runtime | Full-suite run after cleanup fix | Added supervisor tests | Failures |
|---|---:|---:|---:|
| Python 3.11.9 | 477 passed in 49.90 s | 9 passed in 0.22 s | 0 |
| Python 3.15.2 | 477 passed in 54.52 s | 9 passed in 0.19 s | 0 |

All 486 current cases were exercised on each runtime across these two runs;
no extra monolithic 486-case run was performed. Existing tests: 398; new execution
tests: 88. Further testing stopped at the owner's instruction to close the step.

The installed wheel was built with `pip wheel . --no-deps --no-build-isolation`,
installed into `.review-build/venv`, and exercised using Python 3.15.2 with `-I`
from outside the checkout. Its bounded worker returned the expected AST, reported
both launcher/interpreter PIDs and ran under the configured job. The imported
module path was inside that environment's site-packages, not the source tree.
No additional dependencies or interpreter installations were needed.

## What was exercised

- Exact and limit-plus-one source bytes, raw strings (including unfinished strings),
  comments (including unfinished comments and CRLF line endings), identifier length,
  numeric digits, token count, delimiter depth, unary prefixes and reference segments.
- All ten immediate collection contexts at 1,000/1,001 items, independent AST
  postchecks, units adjacent to properties, bundles, repeated Constraints blocks,
  Unicode/escapes and long flat expressions whose AST depth exceeds delimiter depth.
- Flat protocol round trips, field/type/version validation, duplicate JSON keys,
  invalid spans, cycles/forward references, unreachable records, deeply malformed
  JSON, result length boundaries and incorrect worker frames.
- Real OS allocation denial for a 600 MiB allocation inside a 512 MiB job; this
  proves allocation enforcement, not a working-set ceiling. Unexpected exits are
  kept distinct from confirmed allocation failures.
- Actual timeout with a blocked input writer, direct and venv interpreters,
  descendant termination, cancellation, job-assignment failure while suspended,
  malformed worker output, no-fallback backend errors, busy admission and cleanup
  failure disabling subsequent requests.
- Injected deadlines during preparation, launch, delivery, decoding and cleanup.
  Real elapsed-time behavior is separately measured; mocks alone do not establish it.

An intermediate stress run found two cleanup issues: a pending synchronous write
could outlive termination, and job accounting could reach zero before all retained
process handles signaled completion. Cleanup now explicitly cancels Windows I/O,
joins the writer and waits on descendant handles. It never closes the pipe handle
under an outstanding write. The failing scenarios were rerun after the fix.

## Resource measurement method

`benchmarks/step42_bounded.py` performs 20 fresh requests per case and runtime.
Cases are 100 components, 1,000 components, combined limits, and a late syntax error.
The combined valid case has exactly 131,072 source bytes, a 16,384-byte string,
delimiter depth 64 and 1,000 model components, with comments capped individually
at 32,768 bytes. All profile limits still apply together.

The report records nearest-rank p95, parser construction/lexing/parsing/AST timing,
end-to-end time including delivery/reconstruction/cleanup, OS job committed-memory
accounting, worker OS peak working set and supervisor observations of process peaks.
The parse timer conservatively also includes the preflight token pass. Worker
working-set reporting includes result serialization; polling is supplementary and
does not enforce the memory limit. Error rows record end-to-end duration and syntax
code; they do not expose detailed worker memory metrics through the public exception.

Preliminary measurements taken during concurrent correctness testing were discarded.
Final performance runs are serial. The 20-sample p95 is a small reference-machine
sample, not a universal or statistically precise capacity guarantee.

## Integrity and remaining review gates

All 12 frozen-file SHA-256 checks from STEP_4_2_VERIFICATION.md passed. The three
frozen Step 4.1 documents match their original review archive. All 34 source/test
files in the prior Step 4.2 review ZIP remain byte-identical. The extension adds
a separate execution package and tests; it changes no existing parser or AST code.

The owner approved closure on 2026-11-18; see STEP_4_2_APPROVAL_RECORD.md.
This does not assert a new independent review or a separate freeze action. Review ctypes structure/API
bindings, process/handle lifetime, lexical counter equivalence and the parent-memory
scope in particular. The parent is not subject to the worker's job cap. Windows is
the only bounded backend; other platforms fail explicitly. No cross-process global
admission limit is promised. The deadline is an OS cancellation point, not a hard
real-time scheduling guarantee. In-envelope input is not guaranteed to parse within
every resource target for every possible grammar shape.

## Final benchmark results

Reference environment: Windows 11 build 26300, AMD64 Family 25 Model 117 Stepping 2,
16 logical CPUs. Twenty samples per case per runtime, run serially. Each runtime
returned 60 valid ASTs and 20 expected SYN_UNEXPECTED_EOF diagnostics, with no
unexpected failures or timeouts.

| Python | Case | Parse p95 (s) | Maximum worker working set (MiB) | Maximum job commit (MiB) | Maximum end-to-end (s) |
|---|---|---:|---:|---:|---:|
| 3.11.9 | ordinary | 0.188 | 29.0 | 24.3 | 3.375 |
| 3.11.9 | near_components | 1.735 | 73.2 | 69.2 | 6.484 |
| 3.11.9 | combined | 1.469 | 74.2 | 70.5 | 5.000 |
| 3.11.9 | late_error | not recorded | not recorded | not recorded | 4.281 |
| 3.15.2 | ordinary | 0.182 | 32.2 | 27.1 | 3.705 |
| 3.15.2 | near_components | 1.316 | 77.7 | 72.3 | 4.493 |
| 3.15.2 | combined | 1.473 | 78.8 | 73.4 | 4.827 |
| 3.15.2 | late_error | not recorded | not recorded | not recorded | 4.167 |

All measured valid-case parse p95 values were below 2 seconds, worker working-set
peaks below 256 MiB and job commit peaks below 512 MiB. Every request completed
within 10 seconds. The OS hard cap was verified by separate allocation-denial tests,
not inferred from these low ordinary-memory peaks. JSON evidence is retained in
`benchmarks/results/bounded_python311.json` and `bounded_python315.json`.

Parent allocation profiling was not performed: the owner directed closure with
necessary testing only. The parent-memory exclusion remains explicit. No expanded
capacity or universal performance guarantee is claimed.
