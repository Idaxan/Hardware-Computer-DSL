# Computer Hardware DSL — Step 4.2 Lexer and Parser Design Brief

**Version:** 0.1 — PROPOSED, NOT APPROVED OR FROZEN  
**Allowed activity:** Design, documentation, read-only analysis, test-case proposals  
**Disallowed until approval:** Implementing or modifying production lexer/parser, AST contracts, frozen grammar, or semantic engines

## Objective

Design a production lexer and parser that transforms an input `.dsl` program into the **existing Step 4.1 AST** while preserving the approved Phase 3 syntax and producing meaningful source-located syntax diagnostics. Do not perform catalog queries, unit conversion, configuration materialization, or constraint evaluation.

## Authoritative sources to inspect

1. `AGENTS.md` (update active authorization status, without relaxing freeze boundaries)
2. `docs/PHASE3_LANGUAGE_INTERFACE.md`
3. `docs/STEP_3_6_VERIFICATION.md`
4. `grammar/phase3.ebnf`
5. `grammar/phase3.cfg`
6. `docs/STEP_4_1_ARCHITECTURE.md`
7. `docs/STEP_4_1_AST.md`
8. `docs/STEP_4_1_VERIFICATION.md`
9. `src/hardware_dsl/ast/nodes.py`
10. `src/hardware_dsl/source.py`
11. `tests/test_ast.py`, `tests/test_project.py`, and `prototype/step36_grammar_probe.py`

## Design deliverables for approval

1. **Lark integration plan:** explain Earley as initial diagnostic/conformance baseline, whether LALR might later be used, and how conflicts/ambiguities will be inspected rather than silently auto-resolved. No choice is frozen until reviewed.
2. **Production mapping:** map every frozen EBNF/CFG production to proposed Lark rules, lexer token classes, and appropriate existing AST node/field; mark any adapter rules and why they preserve the accepted language.
3. **Lexical design details:** reserved words, case sensitivity, identifier pattern, string escapes, comments, whitespace, integers/decimals, unary vs binary minus, delimiters, punctuation, semantic-unit spellings.
4. **V2 boundary algorithm:** distinguish a unit identifier after `Number` from the next `Property` identifier when newline has no terminating semantics (e.g., `CoreCount: 8 TDP: 120 W`); handle comments/whitespace and identifiers that happen to be unit names. Avoid relying on a registry to tokenize category/unit spellings. Provide counterexamples and describe deterministic precedence/lookahead.
5. **AST transformation contracts:** spans, preservation of original spellings, `Decimal` (not float), ordering and duplicates, grouped expressions, optional unit identifiers, multiple `Constraints` blocks, forward ruleset references, and no direct domain resolution.
6. **Syntax diagnostics:** error taxonomy, file/line/column offsets, failure examples and recovery policy; distinguish syntax errors from later semantic errors.
7. **Conformance plan:** table of valid and invalid cases, including all frozen V1–V4 requirements, expression precedence, non-associative comparisons, configuration nesting, arrays/objects, comment/string edge cases, and unexpected tokens/EOF. Identify cases that are *syntactically valid* but *semantically invalid*, such as unknown ModelRef and Quantity 0.
8. **Source-example migration plan:** migrate the historical Titan_Workstation_Pro example as a new fixture without changing the original PDFs; label which aspects can be syntax-tested now and which require later semantic support.
9. **Python compatibility:** recommend an actual Python 3.11 runtime test strategy, without reporting it as performed if unavailable.
10. **Phase 4.2 gate:** list precise acceptance criteria, unresolved decisions, expected file changes for implementation, and risks to frozen specifications.

## Required constraints

- Preserve `grammar/phase3.ebnf`, `grammar/phase3.cfg`, and frozen Phase 2/3 documents **unchanged**.
- Treat hardware categories as dynamic `Identifier` values; do not enumerate hardware categories as lexer keywords.
- Reject all approved reserved keywords in ordinary identifier positions (V1); test prefixes and case variants.
- Respect the frozen grammar's precedence and forbid chained comparisons; do not introduce `and`, `or`, `not`.
- Do not conflate syntax AST nodes with catalog models or component instances.
- `ModelRef`, `Components`, `Quantity`, `Category`, `Specifications`, `minSelections`, `maxSelections`, and `PriceDelta` are property identifiers, not new language keywords.
- Keep all repeated `Constraints` blocks in AST order (V4); their actual evaluation is reserved for the constraint engine.
- Explain any grammar ambiguity/incompatibility; do **not** resolve it through undocumented language changes.

## Completion / approval protocol

**Design -> Document -> Verify (review) -> Approve -> Freeze.** Create `docs/STEP_4_2_DESIGN_PROPOSAL.md` and `docs/STEP_4_2_TEST_PLAN.md` as proposed, not approved. Present a short review summary and request explicit approval. **Stop before implementation.**
