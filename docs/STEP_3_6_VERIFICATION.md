# Computer Hardware DSL — Step 3.6: Grammar Verification

**Version:** 1.0  
**Status:** APPROVED AND FROZEN  
**Approved decisions:** V1, V2, V3, V4  
**Phase:** 3 — Language Interface Design

## 1. Scope and verification method

The original documents `DSL_Domain_Modeling.pdf` and `Language Interface.pdf` were reviewed, along with the approved Phase 2 domain decisions and Phase 3 language rules.

Verification included production-by-production review of the EBNF and CFG, inspection of selected example programs, and execution of `prototype/step36_grammar_probe.py` using Lark's Earley parser. The original workstation example has NOT been converted to a production-valid fixture yet.

**Observed prototype result:** 21 of 21 supplied test cases matched their expected syntax acceptance or rejection. To reproduce, install the requirements and run `python prototype/step36_grammar_probe.py`.

This is representative syntax coverage only. It does NOT establish complete language equivalence, parser conflict-freedom, semantic correctness, or production readiness.

## 2. Approved resolutions

### V1 — Reserved keyword enforcement

The lexer must distinguish the 14 reserved spellings (`Desktop`, `Laptop`, `Server`, `Config`, `Constraints`, `Ruleset`, `require`, `else`, `apply`, `contains`, `in`, `true`, `false`, `null`) from `Identifier`. Reserved words are invalid in ordinary identifier positions. Add automated regression tests for these cases.

**Decision status:** Frozen; implementation checks remain to be built.

### V2 — Number/unit/property boundaries

A number followed by a token that could be a unit or the beginning of the next property requires deterministic parsing. A following `Identifier` and `:` starts a new property, and the domain registry validates unit symbols. The parser must not silently consume the next property name as a unit.

Example:

```dsl
CoreCount: 8
TDP: 120 W
```

**Decision status:** Frozen; detailed lexer/parser lookahead and tests remain to be implemented.

### V3 — Migrate original workstation example

The source document's `Titan_Workstation_Pro` example contains original-style inline options (e.g. direct `Socket`, `TDP`, `PriceDelta` fields), unitless power offsets (`+ 100`), and some source examples use comma-separated component properties. Under the approved Phase 3 semantics, options should use `ModelRef`, `Components`, or inline `Category`/`Specifications`; measured constants in expressions have units (e.g. `100 W`), and component-level properties appear as consecutive declarations with no comma separator.

Provide a migrated example and test fixture while preserving the original source PDF unchanged. Do not silently broaden the approved grammar to accept all historical forms.

**Decision status:** Frozen; conversion/test fixture not implemented.

### V4 — Multiple Constraints blocks

A computer model may contain multiple `Constraints` blocks because `ModelItem` repeats. All their `require` checks and referenced rulesets contribute to the overall conjunction of applicable requirements. One failed requirement fails configuration validation; a resolution/type/runtime error must be reported distinctly.

**Decision status:** Frozen; execution rules and tests remain to be implemented.

## 3. Confirmed language design coverage

- Desktop, Laptop, Server declarations
- Extensible categories as `Identifier`
- Components, properties, arrays, nested object literals
- Config groups and options, metadata-driven bundles/quantities
- Reusable rulesets, `require` + `else`, `apply`
- Named property references and unambiguous category aliases
- Arithmetic, comparison, array membership, and measured quantities
- Flexible ordering of model declarations and model items

## 4. Separation of grammar and semantic validation

Syntactic acceptance is different from a valid computer configuration. For example, an empty `Ruleset` or `Config` group parses but violates the approved domain model. So do a non-existent `ModelRef`, `Quantity: 0`, conflicting instance identifiers, incompatible measurement units, or an unsatisfied completion profile. These require semantic validators and are not grounds to rewrite the grammar.

## 5. Production verification still required

- Build and test a production lexer with source-span diagnostics.
- Implement deterministic number/unit boundaries.
- Implement parser, AST, namespace resolver, and semantic validators.
- Create test fixtures for migrated `Titan_Workstation_Pro` and representative valid/invalid scripts.
- Add exhaustive boundary, reserved-word, nested-expression, and malformed-program tests.
- Analyze grammar conflicts when choosing production parsing mode (Earley/LALR).
- Validate representative desktop/laptop completion profiles and optionally server when its profile exists.

## 6. Freeze record

Steps 3.1–3.6 are **APPROVED AND FROZEN**, completing Phase 3 — Language Interface Design. This freeze applies to the approved language design and verification decisions, not to any unbuilt implementation.

Any change to approved syntax or semantics must be explicitly proposed, reviewed, and approved rather than made by a coding agent silently.
