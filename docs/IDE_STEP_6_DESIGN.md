# IDE Step 6 — integration verification and hardening

**IMPLEMENTATION AUTHORIZED; awaiting owner review. 2026-11-19.**

The roadmap's next milestone after initial authoring is integration checking.
Step 6 applies that milestone to the implemented Step 5 subset; it does not silently
expand authoring to configurations, bundles, rules or imported source editing.

Exercise the actual browser emitter through the local API and semantic pipeline;
distinguish syntax success, draft success, completion failure and constraint failure.
Reuse existing tests for malformed source, multiple Constraints, bundle selection,
missing Mongo settings, missing profiles, request limits and admission control.
Add only missing boundary coverage: exact emission boundaries, current-result/export
state checks and Unicode character-to-UTF-16 source selection.

Factor small pure browser boundary functions for direct Node testing without DOM
dependencies. Preserve production parser/AST/engine contracts. Any discovered issue
is fixed in the IDE layer. No dependency installation, database writes, commits or
freeze. Imported source remains read-only. Stop after Step 6 for review.

Acceptance: focused IDE suite passes on Python 3.11; emitted DSL reaches semantic
validation correctly; numeric/identifier injection is rejected; stale or dirty
state cannot enable export; non-BMP spans map correctly; source locations remain
traceable. Document residual browser, platform and persistence limits honestly.
