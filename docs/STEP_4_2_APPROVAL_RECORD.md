# Step 4.2 approval record

**Status: COMPLETE AND APPROVED**

**Owner approval date: 2026-11-18 (America/Managua)**

The owner instructed: "let's keep the testing to the minimum necessary to this
project, let's finish the step and document it approved what you take as finished."
This closes Step 4.2 for the delivered scope below. No further exploratory testing
is required for this closure. This records owner approval, not a claim that a new
independent review occurred. A separate freeze action was not requested; this record
does not label Step 4.2 frozen. Steps 4.3-4.8 remain unauthorized.

## Completed and approved scope

- Production Lark Earley lexer/parser, explicit ambiguity reporting, source spans,
  structured syntax diagnostics and transformation to the frozen Step 4.1 AST.
- Approved lexical profile and V1-V4 behavior, executable grammar resource packaging,
  migrated workstation fixture and the existing parser/AST regression suite.
- Separate Windows `parse_program_bounded(text, *, source_id)` service with approved
  source/token/structural limits, 512 MiB per-process and aggregate job commit caps,
  a 10-second cancellation deadline, process-local single-worker admission and bounded
  transport. The existing in-process parser and AST contracts remain unchanged.
- Flat AST transport, structured operational failures, suspended job assignment,
  descendant cleanup and cancellation of blocked pipe writes.
- Implementation/verification documentation and refreshed `step_4_2_review.zip`.

## Evidence accepted for closure

On each of Python 3.11.9 and Python 3.15.2, the full 477-test suite passed after the
cleanup fix. The nine subsequently added supervisor tests also passed on each
runtime. Thus all 486 current test cases were exercised successfully per runtime
across those two runs; there was no additional monolithic 486-test run. There are
88 new execution tests and 398 unchanged existing tests. The historical 21-case
prototype remains unchanged and is included in existing regression coverage.

The real Windows tests verified allocation denial, timeout, cancellation, job
assignment failure, direct/venv interpreters, descendant cleanup and invalid IPC.
An installed-wheel smoke test passed outside the checkout. Both runtimes completed
80 benchmark requests each: 60 valid results and 20 expected late syntax errors.
All representative performance targets were met; see the bounded verification report.

Frozen Phase 2/3 artifacts, Step 4.1 contracts/documents and previous parser/test
files were checked for integrity. No new dependencies, interpreter installations,
commits or Step 4.3 implementation were introduced.

## Accepted limitations and deferred work

The bounded backend is Windows-only and admission is per caller process. The job
memory cap does not cover parent-process memory. The deadline is a cancellation
point, not a hard real-time return guarantee. Representative benchmarks cannot
prove that every in-profile Earley input finishes within target. Detailed parent
allocation profiling and additional exploratory stress campaigns are deferred at
the owner's request to finish with necessary testing only.

Unexplained worker failures are not falsely reported as proven memory-cap hits.
Semantic validation, catalog resolution, configuration materialization, constraint
evaluation, MongoDB integration and the CLI remain outside this completed step.

Earlier proposed/awaiting-review wording in historical documents is superseded by
this approval record for the delivered scope; frozen Phase 3/Step 4.1 documents
are not rewritten.
