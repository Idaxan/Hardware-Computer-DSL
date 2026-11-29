# IDE Step 8 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-20.**

Added one integrated case that uses the real JSON catalog API to load categories,
search CPU products, retrieve product details with snapshot consistency, and pass
the record through the actual JavaScript picker, project encoder/decoder and DSL
emitter. Python parses the output and checks the category, local name and ModelRef.
The same case checks rejection of duplicate/reserved/malformed instance names.
Static resource tests cover both new scripts and security headers.

Existing IDE tests cover pagination, category/search filtering, changed snapshots,
missing Mongo configuration, sanitized API errors, parsing, project round-trips,
validation and export guards. No new live Mongo run or dependency installation.
JavaScript syntax checks passed for picker.js, picker-ui.js and app.js.

Browser follow-up on 2026-11-20 used an isolated local test server and confirmed:

1. Connect, open authoring, and load the JSON catalog (27 products).
2. Navigate from products 1–10 to 11–20 and back.
3. Filter to CPU and search `a6`; inspect `sample-cpu-a6`.
4. Add it as `MainCPU`; reject a second addition with the same instance name.
5. Disable catalog addition while the component form has pending edits; discard those edits.
6. Apply the draft, parse it, and validate successfully in draft mode. The result
   correctly retained `profile_missing`; this does not establish complete-system compatibility.
7. Save the editable project through the browser download.

Browsing filters incorrectly triggered the parent authoring input listener and
invalidated the generated source. The listener now ignores inputs inside the
catalog picker; actual additions still mark the draft dirty. JavaScript syntax
checking passed. The browser connection repeatedly expired during the subsequent
project-open operation, so reopening the saved file and browser verification of
this final event-handling fix remain unconfirmed. Automated project round-trip
coverage is separate evidence, not a substitute for those UI checks. Catalog
switching and responsive layout also remain manual review limitations.
No claim of automatic compatibility filtering or real-world product certification.

Follow-up command: `.\.venv311\Scripts\python.exe -m pytest tests/ide -q`.
Final Python 3.11 IDE suite: **106 passed, one existing Starlette/HTTPX warning in
30.63 seconds**. No failures or skipped cases. `node --check ide/frontend/author-ui.js`
also passed after the input-listener fix. The temporary test server was stopped.
During initial Step 8 verification, all 12 protected hashes matched; all 80 Phase 4
source/test files were byte-identical to phase4_checkpoint.zip.
