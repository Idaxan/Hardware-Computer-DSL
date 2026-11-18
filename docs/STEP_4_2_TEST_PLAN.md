# Step 4.2 — Lexer and parser test plan

**Status: PROPOSED — AWAITING APPROVAL**

Version 0.1, 2026-11-17. Test design only. No automated test source or fixture file
is created by this plan. Follow STEP_4_2_DESIGN_PROPOSAL.md and the frozen EBNF/CFG.

## 1. Layers and proposed files

After explicit approval, add tests/lexer/test_tokens.py, test_literals.py and
test_boundaries.py; tests/parser/test_conformance.py, test_ast_mapping.py,
test_expressions.py, test_diagnostics.py and test_packaging.py. Add named fixtures
under tests/fixtures/syntax/ and tests/fixtures/migrated/, with a migration provenance
document. Keep existing tests/test_ast.py and tests/test_project.py unchanged unless
an explicit frozen-contract correction is approved.

Each case records its ID, grammar production/V decision, full source, syntax outcome,
expected AST fields/shape, spans or error code, and separate future semantic expectation.
Use small explicit assertions; snapshots may supplement, not replace, those checks.
No placeholder/skipped test should be counted as completed conformance evidence.

- Lexer tests inspect token kinds, lexemes and original offsets independently.
- Parser tests call the new public facade, never the historical probe as a substitute.
- Transformer tests assert exact dataclass types, ordering, operators and literal data.
- Diagnostics assert code/location and useful expected token labels; avoid coupling to
  unstable full Lark exception text.
- Bounded generated nesting/trivia variants may use deterministic stdlib/pytest loops;
  no extra testing dependency is proposed. This is finite coverage, not equivalence proof.

## 2. Existing evidence and provenance

Step 4.1 has 28 collected pytest items: 16 AST/source cases, 10 import cases,
one dependency-pin check, and one wrapper executing the historical 21-case probe.
The wrapper is new Step 4.1 code; the 21 underlying cases are historical and unchanged.
This is not 49 tests. Retain the wrapper and original script. Independently parameterize
the 21 source strings against the new parser after approval. Extract/import the fixtures
without making the historical parser implementation the production oracle. Check its
original mismatch list since its exit status alone does not detect mismatches.

The original probe has automatic ambiguity resolution and permissive escape matching;
its 21 observed outcomes do not decide untested lexical edge cases or demonstrate
production precedence, AST correctness, spans, domain validity or runtime compatibility.

## 3. Basic grammar and nested structures

The notation P{...} below means the body of `Desktop "D" { CPU Main { ... } }`;
C{...} means the body of `Desktop "D" { ... }`; R(expr) means
`Ruleset R { require expr else "failed" }`. Expand these to full source in fixtures.

| ID | Input/context | Expected syntax and AST assertions |
|---|---|---|
| G01 | Empty input; whitespace-only; comments-only | Program with empty declarations, defined Program span |
| G02 | Desktop/Laptop/Server "D" {} | Correct model_type and StringLiteral name |
| G03 | Ruleset before/after model; mixed item order | Preserve all declaration/item ordering |
| G04 | C{FutureAccelerator Main { CustomMetric: 4 }} | Dynamic category/property identifiers accepted without registration |
| G05 | P{A: "x" B: 1 C: 1.25 D: true E: false F: null} | Correct scalar classes, int/Decimal and raw lexemes |
| G06 | P{A: [] B: {} C: [true, null, {K: [1, 2]}]} | Empty/nested arrays/objects, original entry order |
| G07 | P{A: {"true": 1, K: 2, K: 3}} | Quoted reserved key valid, duplicate entries retained |
| G08 | P{A: [1 2]}, P{A: [1,]}, P{A: {K: 1,}} | Syntax rejection of missing/trailing commas |
| G09 | P{A: 1, B: 2} | Component-level comma rejected |
| G10 | P{A: {K: 1 L: 2}} | Object missing comma rejected, not repaired by V2 |
| G11 | C{Config Choices { minSelections: 1 A {} maxSelections: 2 B {} }} | Mixed properties/options retain order, empty options parse |
| G12 | C{Config Choices { A {ModelRef: "missing" Quantity: 0} }} | Parse; missing model/zero quantity deferred |
| G13 | Components: [{ModelRef: "ram-1", Quantity: 2, InstancePrefix: "RAM"}] in option | Nested bundle shape retained; no materialization |
| G14 | Category: "CPU" Specifications: {Socket: "AM5", TDP: 120 W} in option | Inline shape retained, no registry checks |
| G15 | Config nested inside option; component nested in component | Reject: neither is allowed by the respective property-only body |
| G16 | Ruleset R { apply Other } | Reject: Ruleset permits only RequireRule |
| G17 | P{A: 1 A: 2}; duplicate instances/groups/models | Parse and preserve duplicates, no symbol-table validation |
| G18 | R(Main.Specifications.Socket == "AM5") | Three Reference parts with exact text and spans |
| G19 | R(Main), R(Main.), R(Main..Socket) | Reject malformed or one-segment references |
| G20 | R({K: 1}); R([1+2]); R([{K: 1}]) | First two reject; last parses (require Boolean check is later) |

G13/G14 are option-body fragments and must be placed inside an actual configuration
option. They are not top-level DSL programs or proof of valid configurations.

## 4. V1 exhaustive reserved-word matrix

Parameterize all 14 exact spellings: Desktop, Laptop, Server, Config, Constraints,
Ruleset, require, else, apply, contains, in, true, false, null.
For each, substitute K in each otherwise valid template below; require syntax rejection:

1. Category: `Desktop "D" { K Main {} }`.
2. Instance: `Desktop "D" { CPU K {} }`.
3. Property: `Desktop "D" { CPU Main { K: 1 } }`.
4. Group: `Desktop "D" { Config K {} }`.
5. Option: `Desktop "D" { Config G { K {} } }`.
6. Ruleset declaration: `Ruleset K {}`.
7. Apply target: `Desktop "D" { Constraints { apply K } }`.
8. First path segment: R(K.Socket == "X").
9. Later path segment: R(Main.K == "X"); repeat for a third segment.
10. Unquoted object key: P{A: {K: 1}}.
11. Unit position: P{A: 1 K}.

Control cases: keyword K as quoted model name/string/object key succeeds; K plus suffix
`X` is a single identifier; case-changed nonreserved variants remain identifiers.
Test each actual keyword in its valid grammatical role. Reserved true/false/null as
values remain valid. Metadata ModelRef/Components/Quantity/Category/Specifications/
minSelections/maxSelections/PriceDelta and category/unit spellings remain IDENTIFIER
or PROPERTY_NAME, not keywords. `and`, `or`, `not` can name properties, but cannot
operate as logical expression syntax. Test both facts.

## 5. V2 quantities and adjacent properties

| ID | Property/config fragment | Expected result |
|---|---|---|
| B01 | `CoreCount: 8 TDP: 120 W` | Exactly two properties; first unit None, second W |
| B02 | B01 with LF, CRLF, block comments and line comments between tokens | Same AST content, correctly shifted spans |
| B03 | `X: 8 W: 120` | W is next property; first value unit None |
| B04 | `X: 8 W Y: 9` | First unit W; Y second property |
| B05 | `X: 8 MysteryUnit` | Unknown unit retained, no parser error |
| B06 | `X: 8 /* : ignored */ W /* gap */ : 9` | W property, colon in comment ignored |
| B07 | `X: 8 Y: "W: 9"` | Colon in string never changes token boundary |
| B08 | `Config G { minSelections: 1 Basic {} }` | Basic option; not eagerly consumed as unit |
| B09 | `Config G { P: 1 W Basic {} }` | P measured with W, followed by Basic option |
| B10 | `[8 W, 9]`; `{A: 8 W, B: 9}` as values | Delimiters and measured value retained |
| B11 | `{A: 8 B: 9}` as value | Missing object comma remains syntax error |
| B12 | `X: 8 true: 9` | Reserved-word syntax error |
| B13 | `X: 8 W Extra` | Stray identifier rejected, not swallowed into unit |

For each positive case assert tokens as well as AST properties/units and their source
slices. Repeat with an arbitrary new unit spelling; outcomes cannot depend on registry
contents. Treat unknown or dimensionally incompatible units as future semantic tests.

## 6. Strings and numbers

Cases governed by lexical clarifications in design section 5 are **conditional on
approval**. Do not convert a proposal into an assertion about frozen lexical intent.

| ID | Cases | Proposed expectation |
|---|---|---|
| L01 | Empty/Unicode strings, escaped quote/backslash/slash | Decode correctly, preserve exact quoted lexeme |
| L02 | Escaped b/f/n/r/t, four-hex Unicode, paired surrogates | Decode per proposed JSON-style profile |
| L03 | Unknown escape, short/bad hex escape, isolated surrogate | Located lexical diagnostic |
| L04 | Unterminated quote, raw newline/control in string | Located lexical diagnostic |
| L05 | Comment markers inside string; quotes inside comments | No premature token/statement termination |
| L06 | Line comment at EOF; multiline block; unterminated block | First two accepted; last lexical diagnostic |
| L07 | Nested comment opener | First closing marker ends comment under nonnesting proposal; remaining source determines result |
| L08 | 0, 001, 1.200, +5, -5, -0.00 in Value positions | Exact lexeme, int/Decimal, Decimal scale/sign retained |
| L09 | - 5 or -/*c*/5 as property value; --5 as property value | Reject under proposed contiguous single-sign Number profile |
| L10 | - 5, --5, +-5 in expressions | Accept as unary-expression structure |
| L11 | .5, 5., 1e3, 120W | Reject under proposed numeric/spacing profile; approval required |
| L12 | 120 W, 120/*c*/W | Accept numeric/unit separation, unit still unresolved |
| L13 | Very long numbers and deep input | Explicit resource-policy behavior; never call a resource limit a grammar restriction |
| L14 | Form feed, other Unicode whitespace, leading BOM | Assert only the profile explicitly approved, no implicit regex broadening |

## 7. Expressions and precedence

Embed each expression in R(expr). Numeric standalone expressions parse even if not Boolean.

| ID | Expression | Expected tree/outcome |
|---|---|---|
| E01 | `1 + 2 * 3` | +(1, *(2,3)) |
| E02 | `10 - 3 - 2` | -(-(10,3),2) |
| E03 | `8 / 4 * 2` | *(/(8,4),2) |
| E04 | `(1 + 2) * 3` | *(Grouped(+(1,2)),3) |
| E05 | `-+Main.TDP * 2` | *(Unary(-, Unary(+, Reference)),2) |
| E06 | `Main.TDP-5 W`, `1-2`, `1+-2`, `1--2` | Binary signs retained, no greedy signed-number swallowing |
| E07 | `-5 < 0` | Comparison(Unary(-,5),0), exactly one canonical parse |
| E08 | `[-5]` | Array of signed NumberLiteral; not unary expression element |
| E09 | `A.X < B.Y < C.Z` | Reject second comparison |
| E10 | `A.X in [1] == true` | Reject chained membership/comparison |
| E11 | `(A.X < B.Y) == true` | Accept parenthesized comparison |
| E12 | `[1, 2] contains A.X`; `A.X in [1, 2]` | Correct left/right operand order |
| E13 | `A.X >= (B.Y + 100 W) * 1.2` | Exact nesting, units, Decimal, spans |
| E14 | Logical &&, and, or, not in operator roles | Reject unsupported expression syntax |
| E15 | `1 / 0`; `1 W + 2 GB`; `1 W + 100` | Parse successfully; runtime/type errors are later |

Parameterize every approved comparison/arithmetic operator and repeat representative
expressions with comments/trivia. Nested parentheses do not authorize chained comparisons
without parentheses. Assert no `_ambig` subtree; capture and review any counterexample.

## 8. V4 and V3 scope

V4: a model with zero, one, two and three Constraints blocks, interleaved with components
and Config groups. Assert separate block nodes and item order; include empty blocks,
multiple require rules and forward/repeated apply targets. Unknown targets parse. A
ruleset declaration after its apply is retained unresolved. Do not evaluate anything.
Later constraint-engine tests must cover conjunction and false versus semantic errors;
Step 4.2 does not claim those tests pass.

V3: create a new migrated Titan_Workstation_Pro fixture only after consulting the source
PDF. Record every migration with original location/text, new syntax and rationale.
Assert syntax and AST mode shapes, PriceDelta placement, power-offset units and property
separators. Negative/control variants distinguish: legacy direct fields parse but fail
later option validation; unitless measured offsets parse but fail later typing; component
commas fail syntax. Catalog IDs/profile validity and compatibility remain unverified.
No original PDF, frozen grammar or historical prototype rewrite.

## 9. Diagnostics and spans

- Missing colon, brace, bracket, parenthesis, operand or else message: expected DSL
  labels and offending-token/EOF position; no repaired AST.
- Unexpected character and lexical unterminated string/comment: stable error category,
  opener-to-EOF span where specified; comments/strings not confused with each other.
- Assert [start,end) slices for tokens, strings with escapes, measured values, unary
  signs, grouped expressions, arrays/objects, properties and declarations.
- Use Unicode before a later token, tabs, LF/CRLF/lone CR, multiline comments and EOF
  without a final newline. Offsets count characters, not encoded bytes.
- For a file exactly `Desktop "D" {}`, Program span is [0,14), line 1 columns 1..15;
  name span is [8,11), columns 9..12. Empty file Program span is [0,0), column 1.
- Missing final brace in `Desktop "D" {` diagnoses EOF at offset 13, line 1 column 14.
- AST spans contain child spans (apart from no exceptions expected here); empty blocks
  include delimiters; comments-only Program uses the full original input range.
- Multiple syntax errors: first error only under proposed fail-fast policy. Internal
  transform failures and resource limits must not be wrapped as ordinary bad DSL.

## 10. Semantic non-rejection controls

Unknown category/unit/ModelRef; duplicate names/properties; empty Config/Ruleset;
Quantity 0/-1; reversed selection bounds; conflicting option modes; unresolved apply;
nonboolean require; incompatible units; division by zero; incomplete Server all remain
syntactically accepted when their source obeys grammar. Preserve evidence for future
validators. Do not add domain mocks or database dependencies merely to parse them.

## 11. Runtime, packaging and regression gates

After implementation authorization and separate permission for any necessary installs:

1. Discover actual Python 3.11; use a separate `.venv311` and approved pinned dependencies.
2. Record `sys.version`, import Lark/AST, install the package and run all pytest items.
   A `feature_version=(3,11)` syntax check or newer-Python run is not this evidence.
3. Repeat on an available newer supported runtime. Report unavailable runtimes honestly.
4. Build/install an ordinary package in an isolated environment and parse from outside
   the checkout to verify the proposed .lark resource is included. Approve the narrow
   package-data change first. No requirements/version modification is assumed.
5. Check baseline hashes for AST/source, existing tests, grammars, frozen docs, PDFs
   and historical probe. Record any explicitly approved exception individually.
6. Keep existing 28 items distinct from new production conformance cases and historical
   21 cases; report passed/failed/skipped counts by layer. Do not overstate coverage.

Acceptance: every production and V1/V2 case has executable evidence, parser returns
correct existing AST nodes/spans, V3 syntax migration is documented, V4 order retained,
error separation holds, remaining ambiguities are resolved through review, and actual
3.11 execution is recorded before claiming compatibility. No catalog/semantic/constraint
engine or Step 4.3 work belongs to this gate. Tests and implementation await explicit approval.
