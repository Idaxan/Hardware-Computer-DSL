**Current status: COMPLETE AND APPROVED.** See `STEP_4_2_APPROVAL_RECORD.md` (2026-11-18), which supersedes earlier awaiting-review text below. No separate freeze action is recorded.

# Step 4.2 - Bounded execution implementation

**Status: IMPLEMENTED - AWAITING INDEPENDENT REVIEW AND APPROVAL**

The owner approved the resource policy and bounded-execution design, including
the 16 MiB result frame, 4 KiB source identifier and 512 MiB aggregate job cap.
This extension does not freeze Step 4.2 or authorize Step 4.3.

## Usage and separation

From an installed project environment on Windows:

```python
from hardware_dsl.execution import parse_program_bounded, ResourceLimitError
from hardware_dsl.parser import DSLParseError

try:
    program = parse_program_bounded('Desktop "Example" {}', source_id="example.dsl")
except DSLParseError as error:
    print(error.diagnostic)
except ResourceLimitError as error:
    print(error.code, error.limit, error.observed)
```

The return value is the existing frozen `Program` dataclass. The in-process
`hardware_dsl.parser.parse_program` remains unchanged and has no operational
resource guarantee. The new service does not resolve catalogs, units, references,
selection limits or hardware compatibility. A resource failure is not a syntax
or hardware validation failure.

## Modules

All implementation is in the new `src/hardware_dsl/execution/` package:

| File | Responsibility |
|---|---|
| policy.py | Immutable approved profile; no public bypass parameter |
| diagnostics.py | ResourceLimitError and ExecutionError |
| preflight.py | Bounded source encoding, incremental raw-token scanning, existing-lexer token budgets, structural and AST collection checks |
| protocol.py | Versioned outcome validation and flat AST record transport |
| windows_job.py | Suspended launch, explicit inherited handles, job limits, pipe transport, cancellation and cleanup |
| worker.py | One request, existing parser, AST postchecks, result and metrics |
| api.py / __init__.py | Public bounded API and process-local nonblocking admission |

No production lexer/parser files, AST classes or grammar productions changed.
No new dependencies are required. The worker runs the current environment's
`sys.executable -I -m hardware_dsl.execution.worker`; install the project into that
environment. Both editable and wheel installs must work; no PYTHONPATH fallback.

## Containment and transport

Create the process suspended, configure the Windows job's per-process and aggregate
committed-memory ceilings, assign the process, then resume it. No breakaway flags
are enabled. The venv redirector and interpreter descendants remain in the job.
Kill-on-close handles unexpected supervisor exit. Explicit termination handles
normal timeout/cancellation. Job membership and retained process handles are used
to verify shutdown; only then can a successful request return.

The standard-library ctypes backend uses an explicit inherited-handle list for
stdin, stdout and a NUL stderr handle. The parent polls output availability;
a single bounded writer thread handles input. Cleanup cancels synchronous Windows
I/O before joining the writer. An unresponsive writer's handle is quarantined,
never closed underneath an active WriteFile; cleanup failure disables further
requests in that service process. No subprocess shell, source temp files, global
interpreter-limit changes or automatic unbounded retry are used.

Requests carry two lengths, bounded UTF-8 source bytes and metadata. A surrogatepass
transport preserves malformed Unicode for the existing parser's diagnostic ordering;
it is not a change to the lexical profile. If an encountered surrogate makes an
oversized input's UTF-8 size undefined, report a lexical encoding diagnostic rather
than incorrectly asserting a valid UTF-8 source-size count.

Results use a four-byte length followed by at most 16 MiB of JSON. Schema validation
rejects duplicate fields, invalid versions/types, cycles/forward references,
unreachable nodes and invalid source offsets. AST records are flat postorder tables:
long binary-expression chains do not require recursive JSON or reconstruction.
Only allowlisted existing dataclasses can be reconstructed. Integers and Decimals
use tagged decimal strings; source spans are reconstructed from original offsets.
The additional record budget is conservatively four nodes per allowed token plus
the Program node, not a new language production. Collections retain order/duplicates.

## Counting and failures

The raw scanner stops overlong strings/comments/identifiers/numbers before regex
work. Significant-token counting uses the existing Lark lexer and property-boundary
adapter. Structural frames count immediate children; the final AST is independently
checked. A malformed token stream is passed back to the original parser so its
earlier syntax failure is not replaced by a later lexical lookahead error. A budget
excess observed first may take precedence over a later syntax error.

Windows memory allocation denial is tested independently. The service does not
invent a precise cap-hit diagnosis from an exit code: worker MemoryError is reported
as `EXECUTION_ALLOCATION_FAILED` with the cap cause unconfirmed; an unexplained exit
is `EXECUTION_WORKER_FAILED`. Syntax, ambiguity, interpreter resource failures,
profile limits, protocol failures and execution-backend failures remain distinct.

## Operational limits

- The active-worker lock is per service process. Separate applications can each
  start a worker; this is not machine-wide admission control.
- The 512 MiB limit bounds worker/job committed memory, not the parent or total
  application RAM. Parent input ownership, encoding and AST reconstruction cost memory.
- The 10-second deadline triggers cancellation. Windows scheduling/cleanup cannot
  provide a hard real-time return guarantee. Cleanup duration is recorded separately;
  late successful completion is converted to a timeout.
- Non-Windows execution or failed job setup reports unavailability without fallback.
- In-envelope inputs may still encounter time, memory or interpreter limits.
  The representative benchmark suite is evidence for tested shapes, not a universal
  complexity proof for Earley parsing.
- Preflight deliberately depends on the existing parser's internal Lark lexer.
  Differential tests and the frozen grammar are its maintenance contract.

## Verification and review

See STEP_4_2_BOUNDED_EXECUTION_VERIFICATION.md for actual runtime results, resource
measurements and remaining freeze gates. New tests are under `tests/execution/`.
The historical 21-case grammar prototype and existing 398 tests remain unchanged.
`benchmarks/step42_bounded.py` runs repeated real service requests with no policy
overrides. Do not use the older sampled-memory benchmark as proof of OS enforcement.
