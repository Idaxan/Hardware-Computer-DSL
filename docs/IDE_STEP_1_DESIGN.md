# IDE Step 1 — local parsing service

**IMPLEMENTED AND APPROVED. See IDE_STEP_1_APPROVAL_RECORD.md.**

Owner approved the local Phase 4 checkpoint commit and installation of FastAPI,
Uvicorn and HTTPX in .venv311 for health/capabilities/parsing endpoints. This does not
authorize validation endpoints, frontend implementation, automatic commits or freezes.

The Phase 4 checkpoint is local commit 65a3c85; no push occurred. The independent
phase4_checkpoint.zip contains the verified pre-IDE source/documentation snapshot.

## Separate package and responsibility

Use src/hardware_dsl_ide beside src/hardware_dsl. No edits to engine modules or frozen
contracts. Future browser frontend belongs in ide/frontend; do not create it yet.
The Python engine remains a callable library. Uvicorn runs a server that waits for
HTTP requests; FastAPI translates JSON into a parse call and JSON results.

One process, one active parse. Use the approved bounded Windows parser only in this
step; do not fall back to unbounded processing or claim non-Windows support.
Service startup itself may run elsewhere but capabilities must report parsing unavailable.

## API v1

- GET /health: liveness only, public, no source/configuration details.
- GET /api/v1/capabilities: authenticated; report parse support and explicit limits;
  validation/catalog/visual editing remain unavailable.
- POST /api/v1/parse: authenticated JSON with documentId, documentVersion and source.
  Strict strings/integer, version 0..2^53-1, nonempty ID <=128 characters, no extra keys.
  Echo identity/version; the caller must ignore stale responses.
- Success HTTP 200: status parsed, AST projection and no diagnostics. Syntax failure
  HTTP 200: status invalid, source diagnostic and no AST. Never call this hardware valid.
- 401 token missing/wrong; 403 browser Origin rejected until a frontend origin is
  configured in a later step; 413 body/source policy limit; 415 non-JSON content;
  422 malformed input; 429 busy; 503 unavailable bounded service; 500 internal failure.
  Parser resource rejection other than source/body size returns 422; timeout 504.

The HTTP body cap is 1 MiB, separate from the engine's 128 KiB UTF-8 source cap.
Other lexical/structural/time/memory limits remain the existing execution policy.
Encode Decimal and large integers as tagged strings in the IDE AST projection;
small integer offsets remain JSON numbers. Preserve original spans and node types.
Do not add UI identities to frozen AST nodes or accept JSON ASTs for execution.

## Local execution and authentication

Runner binds 127.0.0.1:8765 only, without reload, access logs or multiple workers.
Require a caller-provided HARDWARE_DSL_IDE_TOKEN of at least 32 characters; accept it
via X-DSL-Token, never URL/query. Do not write it to files or log it. No browser frontend
is active yet, so reject requests carrying Origin. The service accepts no file paths,
MongoDB URIs or dependency-install commands. No automatic server start at import.

The parser worker is isolated, but HTTP decoding and output serialization are in the
server. No whole-server memory guarantee is claimed. Client disconnect does not
promise immediate parser cancellation; the bounded worker deadline still applies.

## Necessary verification

Test health/auth/origin, strict request shape and bad JSON, body/source limits,
syntax diagnostic/spans, exact numeric serialization, identity/version echo, busy
rejection, operational failure mapping and successful real bounded parse. Perform
one real local HTTP smoke request and stop its temporary server. Run existing CLI
tests to check that adding the separate package did not disturb the engine entrypoint.
Stop for Step 1 review before validation/frontend work or a separate IDE commit.
