# Step 4.2 - Bounded execution design

**Status: APPROVED - IMPLEMENTATION AUTHORIZED**

The owner approved STEP_4_2_RESOURCE_POLICY.md and authorized this design.
The owner subsequently approved this design and authorized implementation. Step 4.2 remains
unfrozen; Steps 4.3-4.8 remain unauthorized. The proposal below records the approved design; implementation evidence is recorded separately.

## Scope and public contract

Keep `parse_program(text, *, source_id) -> Program` unchanged as the in-process
syntax API. Introduce a separate `parse_program_bounded(text, *, source_id) -> Program`
in `hardware_dsl.execution`. It applies the approved profile, returns the same
frozen AST types, and performs no resolution, semantic validation or evaluation.
The existing API does not acquire a memory/time guarantee merely by adding this service.

Proposed modules (not created):

| Module | Responsibility |
|---|---|
| execution/policy.py | Immutable approved defaults and counting definitions |
| execution/api.py | Single-flight admission, deadline and orchestration |
| execution/preflight.py | Incremental lexical budgets and conservative structural counting |
| execution/worker.py | Preflight, existing parser invocation, postcheck, result encoding |
| execution/windows_job.py | ctypes Windows process/job lifecycle and accounting |
| execution/protocol.py | Bounded, versioned transport and AST reconstruction |
| execution/diagnostics.py | Resource, unavailable-backend and worker-failure outcomes |

Use the standard library; no new dependencies. Windows is the first supported
bounded backend. Other platforms, failed job assignment, and unsupported launch
environments fail explicitly with `EXECUTION_UNAVAILABLE`; never fall back silently
to unbounded parsing. The existing syntax API remains portable.

## Request lifecycle

1. Acquire a nonblocking process-local admission lock. Return RESOURCE_BUSY if held;
   do not retain queued inputs. The one-worker default applies per service process,
   not across independently launched applications.
2. Start a monotonic 10-second request deadline before preparation. Check Python
   argument types. A source longer than 131,072 code points cannot fit the byte cap;
   bounded inspection must still preserve invalid-Unicode diagnostics. Do not create
   an arbitrarily large encoded copy to measure length.
3. Create the Windows job and bounded pipes; launch the selected environment's
   interpreter suspended, assign it to the configured job, then resume it. Keep
   shell execution disabled and pass an explicit executable/argument vector.
4. Transfer at most the source budget using incremental encoding, retaining the exact
   source spelling and Unicode offsets. Invalid Unicode follows lexical diagnostics,
   not RESOURCE_SOURCE_LIMIT. The worker performs preflight before Lark parsing.
5. Parse with the existing Earley implementation and explicit ambiguity detection.
   Check all AST collection lengths, encode a result, and deliver through bounded IPC.
6. Validate/reconstruct the AST, confirm all job processes have exited, close handles,
   then release admission. Success requires completion within the deadline.
   Every exception/cancellation path terminates the job and releases resources.

The parent already owns the caller's string; the worker ceiling cannot bound that
existing allocation. Parent encoding, IPC and reconstruction must use bounded buffers.
Pipe reads/writes must be cancellable or overlapped; no blocking read or join may
bypass the deadline. No source text is written to logs or temporary files by default.

## OS memory and cancellation

Set JOB_OBJECT_LIMIT_PROCESS_MEMORY to 512 MiB and KILL_ON_JOB_CLOSE. Propose also
a 512 MiB aggregate job memory limit, including a venv redirector and its actual
interpreter; this is a tighter process-tree budget requiring design approval.
Do not enable breakaway. Use an explicit handle inheritance list excluding the job
handle. Assign before resuming so Python startup is covered. Test both direct and
venv interpreter launches in the actual Codex/terminal environment.

Windows supports separate per-process and job-wide committed-memory limits. They
are distinct from working-set measurements. Record commit accounting and peak
working set separately; 256 MiB remains a working-set target, not a hard RSS cap.
See [Microsoft's extended job limits](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information).

Terminate the entire job at the deadline and on cancellation, including redirector
descendants. Job membership and kill-on-close provide process-tree cleanup. Completion
notifications alone cannot establish every memory-limit event because delivery is
not guaranteed. See [Microsoft's job lifecycle and notification documentation](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects).

A 10-second deadline is a cancellation point on a general-purpose OS, not a hard
real-time return guarantee. Report cleanup duration separately; a late cleanup fails
the end-to-end acceptance target. Never report success before cleanup. A cleanup
failure keeps admission closed and reports EXECUTION_CLEANUP_FAILED.

## Preflight and counting

Implement a linear, incremental resource scanner with explicit string, escape,
line-comment and nonnested block-comment states. Count raw UTF-8 bytes as consumed;
stop overlong unterminated tokens at their limit plus one, before Lark regex work.
Respect the approved lexical profile and source positions without normalizing text.
The scanner is a budget checker, not a second authority on grammar acceptance.

After cheap raw-token limits, use the existing lexer/property-boundary refinement
to count significant tokens. Signed-number tokenization must match the existing
lexer, not a new sign rule. Track delimiter depth, contiguous unary prefixes in
operand positions, and qualified-reference segments; strings/comments are opaque.
Unknown units and dynamic categories remain syntax data. Do not infer semantic validity.

Maintain structural frames for program, model, component, Config, option, Ruleset,
Constraints, array and object. Count only immediate child starts: declaration/rule
headers, property keys followed by a colon, array value starts and object entry
starts. Config properties and options share one count; each Constraints block has
its own count, and the block also counts as one model item. Ignore nested separators.
Match the EBNF's productions; do not count commas or braces globally.

If malformed input makes a frame uncertain, stop that structural inference and let
the existing parser diagnose it within the OS budgets. Independently traverse the
completed AST iteratively to verify every collection length. This postcheck ensures
no over-limit successful result escapes; it is not protection against prior Earley
allocations. Preflight counters and OS limits supply that protection. Differential
tests must prove the scanner does not reject valid in-profile programs.

For syntax failures within all budgets, preserve existing diagnostics exactly.
An observed budget excess may precede a later syntax failure; document this bounded
API distinction. Never label an uncertain structural count as a syntax error.

## Transport and outcomes

Use length-prefixed, versioned JSON with an allowlisted schema, not pickle or arbitrary
class loading. Proposed maximum result frame: 16 MiB; proposed source_id maximum:
4 KiB UTF-8. These are new transport limits requiring approval. Source_id is metadata,
not DSL input. Reject oversized metadata before launch with an argument diagnostic.

Use a flat table of AST node records with child indices to avoid recursive JSON
nesting from long binary-expression chains. Include source_id once, preserve exact
lexemes and ordered tuples, and encode integers/Decimals as tagged decimal strings.
Validate node tags, field types, index bounds, acyclicity, reachability and source
offsets before iterative reconstruction. Bound records by the frame length and
parser token-derived node budget established by tests; do not assume depth 64 bounds
the AST depth. Encode/decode incrementally and test maximum parent allocation.

Preserve DSLParseError diagnostics and ParserAmbiguityError as distinct outcomes.
ResourceLimitError carries code, limit, observed value when known, source_id and
optional span. Use the policy's RESOURCE_* codes plus RESOURCE_RESULT_LIMIT for
transport overflow. Existing interpreter-limit failures stay resource failures;
they are not proof of hitting the OS memory cap.

Classify OS memory excess only with a job-limit event or explicit worker allocation
failure evidence. If evidence is absent, report EXECUTION_WORKER_FAILED with exit
metadata, not an invented memory diagnosis. A MemoryError without confirmed cap
evidence reports allocation failure with the cause unconfirmed. Timeout classification
comes from the supervisor's deadline decision. Never retry without limits.

## Implementation sequence and acceptance gates

1. Approve this design, transport caps, process-local concurrency scope and aggregate
   job ceiling. Then implement protocol/policy and Windows lifecycle with isolated tests.
2. Implement preflight with boundary and differential tests, then integrate the
   existing parser and frozen AST transport. No grammar or AST changes.
3. Test every approved dimension exactly at and one above its limit. Include Unicode,
   escapes, CRLF, unfinished strings/comments, units adjacent to properties, nested
   bundles, duplicate entries and multiple Constraints blocks. Include long flat
   expressions whose AST depth exceeds delimiter depth.
4. Fault-inject job creation/assignment failure, malformed/oversized IPC, allocation
   failure, worker crash, timeout during each phase, parent cancellation and concurrent
   calls. Check handles, actual child PIDs, no orphans, no retained queue and fail-closed
   behavior. Run real OS memory-limit tests in a disposable bounded worker; mocks alone
   cannot prove enforcement. Retain evidence for confirmed and unconfirmed failures.
5. Run the existing 398 correctness tests plus new tests on Python 3.11.9 and an
   available newer runtime. Verify packaged execution, not only the source checkout.
6. On a documented reference machine, repeat ordinary and combined near-limit cases
   at least 20 times per runtime. Report nearest-rank p95, maximum working set, job
   commit accounting, end-to-end duration and cleanup time. Meet 2-second parse p95,
   256 MiB working-set target, OS commit cap and 10-second end-to-end target. Explain
   every resource rejection; do not claim all within-envelope inputs must succeed.
7. Verify frozen-file hashes, update verification and review ZIP, request independent
   review. Missed targets require an explicit policy revision or optimization approval.
   Do not freeze Step 4.2 or start Step 4.3 automatically.

## Evidence at design approval

Only this design and approval status are new. Earlier 398-test results and sampled
resource measurements remain historical evidence; neither validates this proposed
backend. Windows hard limits, protocol bounds, preflight equivalence, aggregate
memory overhead and deadline cleanup remain unimplemented and unverified.

The owner approved implementation of this separate bounded Windows service with
the additional transport and aggregate-job limits above. Cross-process admission
and non-Windows bounded backends are deferred, not silently promised. Subsequent
implementation evidence is in STEP_4_2_BOUNDED_EXECUTION_VERIFICATION.md; the
unimplemented-state description above records the evidence available at design time.
