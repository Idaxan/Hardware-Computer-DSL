# Step 4.1 — Project architecture

Status: IMPLEMENTED FOR REVIEW, NOT FROZEN. Only Step 4.1 is authorized.

## Scope and boundaries

Selected stack: Python 3.11+, Lark, dataclasses, pytest, JSON initially, MongoDB
later, and a local CLI. The src layout makes tests exercise the installed package.
The requested package layout is preserved, with source.py added for shared locations.

| Module/package | Responsibility | State |
|---|---|---|
| source | Positions and half-open source spans | Implemented |
| ast.nodes | Ordered, immutable syntax records | Implemented |
| lexer | Reserved spellings and V2 token boundaries | Namespace only |
| parser | Lark integration and AST transformation | Namespace only |
| catalog | JSON repository interface, MongoDB later | Namespace only |
| domain | Categories, catalog models, instances, schemas, units | Namespace only |
| validation | Name resolution, schema/type/unit checks, diagnostics | Namespace only |
| configuration | Selections, quantities, bundles, names, completion | Namespace only |
| constraints | Ruleset application and expression evaluation | Namespace only |
| cli | Future local commands | Namespace only |

No executable entry point is registered until real commands exist. No JSON or
MongoDB implementation, grammar translation, lexer or parser has been introduced.

## Intended pipeline (not implemented)

Source -> lexing/parsing -> AST -> declaration collection -> catalog/static name
resolution -> schema/type/unit validation -> selection materialization -> active
instance/property resolution -> completion checks and constraints -> report.

Collect declarations before resolving forward references. Resolve category aliases
against active instances. Static and selected-instance validation stay separate.
The AST has no dependency on Lark trees, databases or registry lookup. A syntax
ComponentDeclaration is neither a reusable catalog ComponentModel nor a materialized
ComponentInstance. Inline definitions stay local; catalog specs cannot be silently
overwritten. Semantic results should be separate records, not AST mutations.

## Parser design reserved for Step 4.2

Translate the frozen EBNF/CFG into a reviewed Lark grammar with production traceability;
keep both authoritative texts unchanged. Start with Earley and explicit ambiguity
inspection. Preserve source positions and operators. Consider LALR only after conflict
analysis and equivalent conformance/AST results. The probe's automatic ambiguity
resolution is not evidence of production determinism.

| Decision | Required future verification |
|---|---|
| V1 | All 14 reserved spellings rejected in identifier positions; prefixes, case variants and quoted keys tested. Categories and metadata remain data. |
| V2 | Identifier followed by colon starts the next property after a number, including across comments/newlines. Test registered-unit-named properties, unknown units, arrays/objects and adjacent subtraction. |
| V3 | New migrated Titan_Workstation_Pro fixture, migration record, controlled catalog/profile. Historical PDFs unchanged. Direct-field options may parse but fail semantics; unitless measured offsets fail typing; component commas fail syntax. |
| V4 | All retained Constraints blocks and applied requirements conjoin. Test multiple failures and distinguish resolution/type/unit/runtime errors from false requirements. |

Unit registry membership is a semantic check, not a tokenization dependency.
Signed-number handling must not swallow binary subtraction. These are future
implementation obligations; current tests only establish representational support.

## Outstanding decisions and acceptance gates

1. Step 4.2: escape repertoire, numeric spellings/sign spacing, boundary adapter,
   syntax diagnostics/recovery and final parser mode. Acceptance: inherited syntax
   cases, V1/V2 coverage, precedence/spans, malformed inputs, no unexplained ambiguity
   in the corpus. AST constructors themselves do not validate parsed grammar.
2. Step 4.3: JSON schema, stable catalog IDs, semantic record identity, namespace
   collisions and alias precedence. Acceptance: missing/duplicate/ambiguous names,
   forward references, no implicit persistence of inline definitions.
3. Step 4.4: approved category/property/unit data, unknown-property policy, Decimal
   precision/rounding, arithmetic operation matrix. Acceptance: typing/conversion
   tests, canonical inference only where approved, original measurements retained.
4. Step 4.5: selection input format, deterministic fallback naming, completion data
   for Desktop/Laptop and availability of Server profile. Acceptance: all option modes,
   limits/quantities/collisions; missing profiles cannot yield full-validation success.
5. Step 4.6: repeated-apply reporting and continuation after independent errors.
   Acceptance: V4 end-to-end tests and migrated workstation validation.
6. Later: MongoDB repository parity, CLI output/exit policy, performance budgets,
   serialization/versioning, Python 3.11 CI and transitive dependency locking.

These decisions do not authorize changes to frozen language rules. Follow
Design -> Document -> Verify -> Approve -> Freeze at every step. Review this
implementation, AST contracts and verification evidence before freezing Step 4.1.
