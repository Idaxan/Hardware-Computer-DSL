# Step 4.2 — Local input and resource policy

**Status: APPROVED - ENFORCEMENT IMPLEMENTATION AUTHORIZED**

The owner approved this conservative local-use profile in the conversation on
2026-11-17 and authorized its enforcement design. The owner subsequently approved the bounded-execution design and authorized
implementation, including the transport and aggregate job limits. It does not
freeze Step 4.2, change the approved language, or implement enforcement. Step 4.3
remains unauthorized. All limits below apply together, per parse request.

## 1. Proposed supported input envelope

| Dimension | Inclusive maximum | Counting rule |
|---|---:|---|
| Entire source | 128 KiB (131,072 bytes) | UTF-8 encoding of the exact input, including whitespace/comments; no newline normalization |
| Significant tokens | 10,000 | After trivia removal, before Earley; punctuation/operators count individually; PROPERTY_NAME counts as one |
| Individual quoted string | 16 KiB (16,384 bytes) | Raw UTF-8 token including quotes and escape spellings, not decoded value |
| Individual comment | 32 KiB (32,768 bytes) | Raw UTF-8 comment including markers; line terminator excluded for // |
| Identifier | 256 characters | Complete ASCII identifier spelling, including category, property and unit names |
| Numeric literal | 256 digits | Digits only; sign and decimal point excluded; no interpreter-global limit changes |
| Simultaneously open delimiters | 64 | Combined {}, [] and () depth; ignore markers inside strings/comments |
| Consecutive unary prefixes | 64 | Number of + / - prefix tokens before a primary, ignoring trivia |
| Qualified reference | 32 segments | Identifier segments, not dots |
| Items in any one list/block | 1,000 | Array elements, object entries, properties/options/model items, requirements, constraint items or top-level declarations; count immediate children |

One KiB is 1,024 bytes. Each limit is independent: a 1,000-element array is allowed
only if the entire program also meets byte/token/depth limits. Duplicate entries and
semantically invalid declarations still count. No hardware-category-specific limits
are introduced. Nested collections are additionally bounded by source and total tokens.

For malformed source, a structural counter may only count unambiguously identified
constructs; it must not pretend an inferred count is valid syntax. The byte/token/depth
budgets and isolated execution remain backstops. An overlong unterminated string/comment
must be stopped as soon as its token budget is exceeded, without scanning the whole
remaining source through an expensive regex. Escaped quotes and comments must be handled
lexically, not with naive delimiter counting.

These numbers are a proposed envelope, not a demonstrated guarantee that every input
within it finishes successfully. Boundary and combined-load tests are a freeze gate.

## 2. Proposed memory, time and concurrency budgets

| Resource | Proposed limit/target | Meaning |
|---|---:|---|
| Peak working set | 256 MiB target | Entire worker process, including interpreter/imports/source/tree/AST; sample/record high-water mark |
| Worker private committed memory | 512 MiB hard ceiling | OS-enforced per-request allocation ceiling, not a polling-only working-set estimate |
| End-to-end request wall time | 10 seconds | From bounded preflight start through worker startup, parse, transformation and successful result delivery/worker cleanup |
| Normal parse latency | 2 seconds p95 target | Parser construction plus parse/AST conversion; excludes Python startup and input I/O; measure at least 20 samples per representative case |
| Concurrent parses | 1 active worker | Local default; avoid multiplying the memory ceiling across simultaneous requests |
| Pending input queue | No unbounded queue | Caller serializes requests or explicitly returns busy; do not retain arbitrary queued source buffers |

One MiB is 1,048,576 bytes. Working set and private committed memory are different
measurements: the existing benchmark measured working set, not committed memory.
The 512 MiB hard-commit ceiling has not been validated by that benchmark. On Windows,
an isolated process/job with an enforced memory allocation limit is the proposed
implementation direction; a 50 ms sampler alone cannot promise a hard ceiling.
Check that worker spawning/termination includes the actual interpreter, not just the
venv redirector. Ensure no worker remains after failure or timeout.

The calling process has its own memory overhead; this is a worker ceiling, not a
512 MiB guarantee for the entire application or machine. Limit result serialization
and delivery inside the same request budget. Normal worker exit may return a structured
limit diagnostic; forced termination must be classified by the supervisor, not lost
as an unexplained parser crash. OS isolation details require implementation review.

For a desktop tool, the target is a quick response on routine models and a bounded
failure on excessive work. The 10-second deadline is an operational cancellation
point, not permission to call a slow but grammatically valid program a syntax error.

## 3. Basis for the choices

The corrected Python 3.11.9 run in STEP_4_2_RUNTIME_RESOURCE_REVIEW.md observed:

- 1,000 components: about 1.2-1.3 seconds parsing, 73.3 MiB peak working set.
- 1,000 array elements: about 0.34-0.48 seconds, 50.7-50.8 MiB.
- 10,000 components and 10,000 array elements: both cold/warm cases exceeded the
  exploratory 512 MiB working-set threshold.
- 300 nested arrays/parentheses completed, but that isolated result does not establish
  safety for all combinations of depth, breadth and token size. A depth of 64 leaves margin.
- A 1,000,000-character string used about 484 MiB. A 100,000-character string used
  about 75.8 MiB. A 16 KiB individual-string cap and 128 KiB whole-source cap avoid
  treating the million-character case as a supported ordinary workload.

The chosen identifier, numeric, token and comment caps are engineering judgments,
not measured failure boundaries. The 2-second p95 and 256 MiB target are likewise
proposed acceptance targets; existing one-sample results cannot establish a percentile.
Mixed-case and repeat measurements must verify them before a performance claim.

## 4. Enforcement contract to approve separately

Keep `parse_program(text, *, source_id)` and all frozen AST contracts intact. The
current parser remains an in-process syntax API; it currently offers none of these
profile guarantees. A separate bounded execution/caller service should own policy,
isolation and cancellation. It must not silently expand the frozen parser signature,
alter lexical acceptance or introduce a Step 4.3 semantic engine.

Enforce cheap source/token limits before expensive grammar/regex work. Per-list
limits require careful token-aware counting or bounded parser integration; do not
claim an AST-only check protects allocations already made by Earley. Review that
design before implementation. Ordinary input errors still use DSLParseError; policy
failures use a distinct resource outcome, never a failed hardware requirement.

Proposed resource codes (not implemented public API):

- RESOURCE_SOURCE_LIMIT / TOKEN_LIMIT / STRING_LIMIT / COMMENT_LIMIT.
- RESOURCE_IDENTIFIER_LIMIT / NUMBER_LIMIT / DEPTH_LIMIT / UNARY_LIMIT / PATH_LIMIT / ITEM_LIMIT.
- RESOURCE_MEMORY_LIMIT / TIME_LIMIT / BUSY.

Report the configured limit, observed count when available, source_id and a span
when safe to locate. Never truncate source, silently drop items, normalize away
bytes, raise interpreter-global limits, retry without limits or resolve ambiguity
automatically. Unexpected crashes remain distinct from confirmed policy termination.
For invalid Unicode input, preserve the existing lexical-error distinction; a failed
UTF-8 encoding must not be mislabeled as a source-size excess.

An oversized program can still belong to the approved DSL. The message should say
it exceeds the local execution profile, not that its syntax/hardware is invalid.

## 5. Required evidence before claiming bounded support or freezing

1. Owner approval of this policy and separate authorization of its enforcement design.
2. Implement bounded execution without changing frozen grammar or AST contracts.
3. Exact-boundary and limit-plus-one tests for every dimension; verify units and
   counting across Unicode, escapes, comments, CRLF and nested delimiters.
4. Run compound cases near multiple maxima, including valid input and malformed
   input with a late error; confirm no false syntax rejection within the profile.
5. Repeat representative ordinary and near-limit cases at least 20 times on Python
   3.11.9 and an available newer version; record machine/runtime and p95 timing.
   Target p95 <= 2 seconds and peak working set <= 256 MiB on the reference machine.
6. Prove forced timeout and OS memory-cap handling in isolated tests, including
   correct classification, timely cleanup, no orphan workers and no unbounded queue.
7. All 398 current correctness tests continue to pass. Frozen integrity checks pass.
8. Independent review approves the policy, enforcement and evidence before freeze.

If combined near-limit cases miss the targets, reduce the profile with owner approval
or authorize profiling/optimization; do not silently switch to LALR or claim larger
capacity. If users need 10,000-item inputs, treat that as a separate capacity objective.

## Approval record

The owner replied "approved" to the request to approve this policy and authorize
its bounded-execution design. The numerical profile is approved; implementation
is now authorized by the subsequent design approval. See STEP_4_2_BOUNDED_EXECUTION_DESIGN.md for the proposed
enforcement and additional decisions awaiting approval. Step 4.2 is not frozen,
and Step 4.3 remains unauthorized. No production code changed in this update.
