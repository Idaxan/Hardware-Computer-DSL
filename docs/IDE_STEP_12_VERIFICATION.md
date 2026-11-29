# IDE Step 12 verification

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

Python 3.11 and existing Node/dependencies; nothing installed.

Final command: `.\.venv311\Scripts\python.exe -m pytest tests/ide -q`

**165 passed, 0 failed, 0 skipped, 1 existing Starlette/HTTPX deprecation warning,
21.64 seconds.** This includes the previous 148 cases and 17 catalog-management
cases. Do not add the earlier focused 16-case run to this total. An initial full
run had one failure in the DOM test double's traversal of plain option objects;
the double was corrected and the final full run above passed. No production fix
was required for that failure. Node syntax checking for catalog-ui.js passed.

Coverage:

- Exact integers beyond JavaScript's safe range and long Decimal values survive
  load, review, portable JSON import and publication without floating-point coercion.
- Nested arrays/objects, null/Boolean/string values, new categories, added/removed/
  changed products and schema-only versus selected-profile review.
- Duplicate keys, unknown categories/fields, reserved category identifiers, invalid
  numeric text/exponents, Unicode, nesting/count/size limits and type failures.
- Changed baseline/changed reviewed document rejection with no publication.
- Exclusive publication, duplicate-revision rejection, temporary-file cleanup,
  registry discovery after a new registry instance, normal catalog loading, and
  original-file byte preservation. All writes occur in pytest temporary directories.
- Authentication, rejected origins, forbidden request fields, path traversal and
  Windows device-name rejection.
- Mongo insert/identical retry/conflicting revision/unavailable driver paths with a
  collection/client test double. JSON remains intact on Mongo conflict/failure and
  driver text/URIs do not leak into responses.
- Real catalog-ui.js handlers with a DOM double: exact number strings, review
  invalidation, quantity-property creation, add/remove product and busy controls.

No real Mongo write was performed for Step 12 tests, and no test catalog was
published into the user's working managed directory. Prior Step 9 live persistence
evidence is separate; it is not claimed as a live run of the new mirror endpoint.
No browser rendering/file-dialog test was performed. DOM-double tests are not
browser evidence; manual click-through and a live mirror are remaining review checks.

The editor preserves numeric values, not original whitespace or numeric spelling
when loading a repository. Publication stores the exact reviewed canonical text.
No manufacturer fact verification, provenance-sidecar update, profile editing or
complete-hardware compatibility claim is introduced. Invalid/incomplete drafts
must be completed before export, and browser download requests need user confirmation
that the file was actually saved. Hard-link publication requires filesystem support.

No frozen specification/engine change, dependency installation, commit, push or
freeze. Stop before Step 13.

Final integrity: all 12 protected SHA-256 baselines and 80 Phase 4 source/test files
matched their recorded baselines. Starter and real-hardware data matched the Step 11
review archive. Documentation links and all catalog UI element IDs resolved;
git diff --check reported no whitespace errors. Review archive: ide_step_12_review.zip,
with SHA-256 manifest, excluding environments, caches, credentials, Git and older ZIPs.
