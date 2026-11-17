# Computer Hardware DSL — Proposed Phase 4: Local Python Implementation

**Version:** 0.1  
**Status:** PROPOSED — NOT APPROVED / NOT FROZEN

## Goal

Create a locally runnable DSL toolchain on the user's PC that loads `.dsl` source, parses it into an AST, resolves hardware references from an extensible repository, validates types/units and configuration selections, evaluates compatibility constraints, and produces intelligible diagnostics.

## Proposed sequence and approval gates

| Step | Deliverables | Completion evidence |
|---|---|---|
| 4.1 Project architecture and AST contracts | Python module map, AST class inventory, parser selection, fixture plan | Reviewed diagrams and approved schemas |
| 4.2 Lexer and parser | Lexer, parser, AST source spans, syntax diagnostics | Tests against approved grammar and migrated syntax cases |
| 4.3 Catalog and name resolution | JSON repository, stable `ModelRef`, scopes, forward references | Missing/duplicate/ambiguous reference tests |
| 4.4 Type and unit validation | Primitive types, semantic types, normalization, property schemas | Property and unit conversion tests |
| 4.5 Configuration engine | Selection limits, option bundles, quantities, instance naming | Valid/invalid option materialization tests |
| 4.6 Constraint engine | Expression evaluator, ruleset application, failure reporting | PSU, socket, memory, chassis fit examples |
| 4.7 MongoDB repository adapter | Persistent catalog implementation, migration/import/export strategy | Repository contract tests against both backends |
| 4.8 CLI and end-to-end validation | `validate`/`parse` commands, docs, sample programs | Reproducible local run and regression suite |

## Proposed technology decisions for Step 4.1

- Python 3.11 or newer.
- Lark parser toolkit; retain Earley mode for early conformance testing, evaluate LALR only if grammar conflict analysis supports it.
- Dataclasses for initial AST nodes; source spans attached for diagnostics.
- `pytest` for production tests, with the provided 21-case probe as reference fixtures.
- JSON-backed catalog repository first, MongoDB adapter after the core engine.
- Local CLI entry point before any GUI, web backend, or e-commerce integration.
- Git repository and `AGENTS.md` to preserve approval/freeze boundaries.

**These are implementation proposals, not previously approved facts.**

## First requested decision

Approve or modify the Step 4.1 project/AST/toolchain proposal. Do not begin production implementation of 4.2–4.8 before their respective approval gates.
