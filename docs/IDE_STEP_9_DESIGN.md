# IDE Step 9 — real hardware catalog

**IMPLEMENTATION AUTHORIZED. 2026-11-20.**

The owner authorized continuing after the proposed real-hardware catalog milestone.
Add two manufacturer-sourced products for each of the nine existing categories.
Keep the synthetic fixtures unchanged. Use existing schema-version-1 repositories,
read-only IDE APIs and picker; no grammar, AST or engine changes.

Keep provenance and omission notes in a sidecar keyed by product ID. Store only
confirmed properties with the same meaning as their DSL field. Omit uncertain
values rather than inventing zero/false defaults. RAM transfer rates and GPU board
power must not be mislabeled as frequency or TDP. Add a separate data-only type
profile with GiB for binary memory capacity. Do not imply full compatibility.

Expose real-json and real-mongo aliases. Publish a new insert-only Mongo snapshot
to the authorized localhost service, preserving existing revisions. A small import
helper should accept an identical existing snapshot but refuse conflicting content.
Provide an editable project and a separate DSL example with explicit limited rules.

Acceptance: all 18 records load and type-check; every record has source and date;
API search/detail and project-to-DSL round-trip work; example constraints distinguish
a passing match from a mismatch; live Mongo export matches JSON if service available.
Run the IDE suite once after changes. Record unavailable-service/browser limitations.
Stop before configuration authoring. No dependency installation, commit or freeze.
