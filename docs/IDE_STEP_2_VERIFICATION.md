# IDE Step 2 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-18.**

Python 3.11.9 on Windows. `pytest tests/ide tests/cli -q`:
**61 passed, one warning in 14.39 s**. This comprises 22 new Step 2 cases, 18 Step 1
cases (capability expectations updated) and 21 unchanged CLI cases. The warning is
the previously documented Starlette/HTTPX deprecation; no replacement dependency
was installed. No full engine suite or performance campaign was repeated.

Step 2 cases cover draft/complete/missing/mismatched profiles, configured choice
metadata, unknown IDs, strict fields and path/URI rejection, syntax/resolution/type/
configuration failures, bundled quantities/selections, repeated rules and blocks,
false versus runtime outcomes, sanitized resource failures, registry loading and
shared parse/validation admission. Semantic cases use the production in-process
parser to avoid repeated worker startup; Step 1 cases still exercise real bounded
parsing, and live Step 2 requests below use the real bounded service.

Real loopback HTTP smoke against the actual module runner passed:

- JSON draft starter: nine instances, eight passing requirements, profile_missing.
- Local MongoDB draft starter: same counts/results; read-only existing snapshot.
- Explicit illustrative-desktop complete mode: passed, completion satisfied.
- Replace CPU A6 with B8 in submitted text only: one ordinary CPU socket mismatch;
  no runtime/type diagnostic falsely substituted for the requirement failure.

The owned temporary server process tree was stopped and port 8765 verified free.
No user database records or source fixtures changed. No new dependencies/interpreters
were installed and no new commit/push occurred.

Integrity verification compares the 12 frozen hashes and original Phase 4 engine/
tests to phase4_checkpoint.zip. Step 2 adds the IDE registry/validation adapter and
configuration, updates IDE API models/app and two Step 1 test expectations. The
frozen grammar, AST, existing domain semantics and Phase 4 source/tests stay unchanged.

Limitations: illustrative/synthetic data, Windows-only bounded parser, no whole-request
hard semantic/resource bound, no product browsing, browser UI or cancellation guarantee.
Step 2 is not automatically approved/frozen by this verification.
