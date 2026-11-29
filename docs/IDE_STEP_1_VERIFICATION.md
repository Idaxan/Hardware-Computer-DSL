# IDE Step 1 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-18.**

Python 3.11.9, Windows; FastAPI 0.165.0, Uvicorn 0.54.0, HTTPX 0.28.1. Exact installed
IDE/transitive versions are recorded in requirements-ide.txt. No Python 3.15 service
verification was performed; dependencies were authorized only in .venv311.

- Initial sandbox test attempts stalled while Windows asyncio created its internal
  loopback socket, before application execution. Only those identified test processes
  were stopped. Tests were then run with local network access enabled.
- Combined `pytest tests/ide tests/cli -q`: 38 passed, 1 failed in 13.56 s. Failure was
  in test request construction: HTTPX refused to UTF-8 encode a lone surrogate. The
  test was corrected to send the deliberately malformed Unicode via escaped JSON.
  No production code change was needed.
- Final `pytest tests/ide -q`: **18 passed in 6.20 s**. The earlier combined run also
  passed all 21 unchanged CLI tests. Do not describe this as one 39-test passing run.
- Real loopback HTTP smoke: launched the actual module runner, verified unauthorized
  capabilities rejection, authenticated parsing of the starter DSL and version echo,
  then stopped only that temporary service. **Passed.** No server was left running.

Coverage: liveness/auth/origin; advertised capabilities; startup token requirement;
real bounded parsing and syntax errors; large integer/Decimal projection; strict request
shape; bad JSON/content type; HTTP/source size limits; invalid Unicode; busy request
rejection; operational error mapping, redaction and admission release after failure.

One non-failing dependency warning remains: Starlette's TestClient deprecates HTTPX
in favor of httpx2. HTTPX is the approved installed test dependency and tests pass;
no unapproved replacement was installed. Review that migration during a future
dependency update, rather than expanding this step.

Existing DSL source/tests and frozen specifications remain unchanged. Optional
dependency metadata and new IDE package/tests/docs are the implementation changes.
No MongoDB writes, new frontend, validation HTTP endpoint or separate IDE commit
was performed. No broader engine regression campaign was needed for this adapter.

## Tutorial walkthrough verification — 2026-11-18

At the owner's request, reran the documented workflow using the existing .venv311.
`pip check` reported no broken requirements. `pytest tests/ide tests/cli -q` passed
**39 tests in 11.36 s**, with the same one HTTPX deprecation warning and no failures.
This new combined result supersedes the earlier partial-run totals for this walkthrough.

Executed the actual PowerShell Invoke-RestMethod/ConvertTo-Json/UTF-8 request commands
against a temporary module-runner server on 127.0.0.1:8765. Verified alive health,
parse-only capabilities, starter parsed with version 1, AST display, broken source
invalid with version 2 and diagnostics, and wrong-token HTTP 401. The token was generated
in memory; interactive Read-Host entry was not automated. Cleanup terminated only the
owned server process tree and verified port 8765 was released; manual Ctrl+C was not
simulated. No server was left running.

Also verified CLI syntax parsing, JSON draft validation (nine instances/eight passing
requirements), read-only MongoDB draft validation with the same counts, and complete
mode with the explicit illustrative-desktop profile (completion satisfied). No database
writes, dependency installation, production code changes, commit or Step 2 work occurred.
Step 1 remains awaiting owner review; verification is not a separate approval/freeze.
