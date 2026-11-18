# Step 4.2 — Lexer and parser design proposal

**Status: PROPOSED — AWAITING APPROVAL**

Version 0.1, 2026-11-17. Design only; no implementation authorization is implied.

## 1. Authority and scope

Use PHASE3_LANGUAGE_INTERFACE.md, STEP_3_6_VERIFICATION.md and both authoritative
grammar/phase3.ebnf and grammar/phase3.cfg. Preserve the AST/source contracts accepted
by STEP_4_1_APPROVAL_RECORD.md. Historical pending-review headings in Step 4.1 files
are superseded by that approval record, not edited retrospectively.

Deliver a future source-to-AST parser only. Do not resolve ModelRef, check registered
units/categories, apply schemas/defaults, materialize configurations, check completion,
evaluate requirements, or implement a CLI/catalog adapter. No AST contract change is
proposed. The examples and grammar sketches below are design text, not executable files.

## 2. Architecture and recommended strategy

Recommend a deterministic token stream, Lark **Earley with explicit ambiguity reporting**,
then a separate AST transformer. Use Lark 1.3.1 already pinned by the frozen project.

| Candidate | Benefit | Risk and decision |
|---|---|---|
| Earley + basic lexer + postlex boundary adapter | Separates lexical policy, retains structural alternatives for inspection | More cost than deterministic LR; recommended initial implementation |
| Earley + dynamic lexer | Useful diagnostic/reference alternative for lexical ambiguity | Cannot combine Lark postlex with dynamic lexing; not the selected production route |
| LALR + same deterministic tokens | Potential faster/lower-memory parser | Optional-unit and following-option lookahead may conflict; evaluate only after conformance and conflict evidence |

Use `start="program"`, `ambiguity="explicit"`, `propagate_positions=True`,
`maybe_placeholders=False`; preserve named operators and delimiters for spans.
Do not use `ambiguity="resolve"` to hide unexplained derivations. Inspect the tree
before transforming. A remaining `_ambig` is an implementation/design diagnostic,
not a semantic error or a reason to silently reject an otherwise valid language form.
Capture a minimal input and derivations and return for review.

LALR is not a prerequisite for Step 4.2 completion. A later switch requires conflict
inspection, identical acceptance and AST/spans on the entire corpus, and a measured
benefit. Do not assign priorities or change productions merely to make it compile.
Regex collisions must be reviewed separately from parse-table conflicts. Additional
analysis dependencies need authorization; strict-mode availability is not a proof
of full language equivalence.

Lark supports independent basic lexing, explicit Earley ambiguity trees, and position
propagation; postlex is limited to basic/contextual lexers. References:
[parsers](https://lark-parser.readthedocs.io/en/stable/parsers.html),
[API](https://lark-parser.readthedocs.io/en/stable/classes.html).
The installed 1.3.1 API documentation was also inspected read-only for this proposal.

### Proposed implementation files (only after approval)

| File | Proposed responsibility/API |
|---|---|
| lexer/tokens.py | Exact keyword map, terminal definitions, maximal-token policies |
| lexer/boundaries.py | `PropertyBoundaryPostLex.process(tokens)`; significant-token lookahead |
| lexer/literals.py | `decode_string(token)` and numeric decoding; no unit registry |
| parser/phase3.lark | Traceable executable grammar translation, packaged resource |
| parser/api.py | `parse_program(text: str, *, source_id: str) -> Program`; `HardwareDSLParser` caches grammar construction |
| parser/transformer.py | `ASTBuilder` builds only existing dataclasses |
| parser/locations.py | `SourceMap`, offset-to-position conversion, span helpers |
| parser/diagnostics.py | `SyntaxDiagnostic`, `DSLParseError`, internal ambiguity/implementation errors |
| parser/__init__.py | Public facade exports after implementation |

No parser-level I/O or repository access: input is an already-decoded string and source
identifier. Future file/CLI boundaries choose decoding. No caller AST mutation. SourceMap
belongs in parser to avoid changing frozen source.py. Grammar resource packaging may
need a narrowly scoped pyproject.toml package-data addition, requiring explicit approval
because Step 4.1 packaging is frozen. No dependency version change is proposed.

## 3. Complete production mapping

The following is a Lark rule design, using uppercase named terminals for the exact
punctuation/keywords. `*`, `?`, and parentheses translate repetitions/optionals;
they do not introduce a new DSL notation. Terminals consume the original characters.
PROPERTY_NAME is an internal refinement of Identifier immediately before colon;
IDENTIFIER is used elsewhere. See section 4 for preservation reasoning.

| Approved EBNF production | Proposed Lark rule body | Existing AST result |
|---|---|---|
| Program | `program: declaration*` | Program.declarations tuple |
| TopLevelDeclaration | `declaration: ruleset \| computer_model` | Pass child |
| ComputerModel | `computer_model: model_type STRING LBRACE model_item* RBRACE` | ComputerModel(model_type, name, items) |
| ModelType | `model_type: DESKTOP \| LAPTOP \| SERVER` | Exact spelling |
| ModelItem | `model_item: component \| config_group \| constraints_block` | Pass child |
| Component | `component: IDENTIFIER IDENTIFIER LBRACE property* RBRACE` | ComponentDeclaration(category, name, properties) |
| Property | `property: PROPERTY_NAME COLON value` | Property(name, value) |
| ConfigGroup | `config_group: CONFIG IDENTIFIER LBRACE config_item* RBRACE` | ConfigurationGroup(name, items) |
| ConfigItem | `config_item: property \| config_option` | Pass child |
| ConfigOption | `config_option: IDENTIFIER LBRACE property* RBRACE` | ConfigurationOption(name, properties) |
| Ruleset | `ruleset: RULESET IDENTIFIER LBRACE require_rule* RBRACE` | Ruleset(name, requirements) |
| ConstraintsBlock | `constraints_block: CONSTRAINTS LBRACE constraint_item* RBRACE` | ConstraintsBlock(items) |
| ConstraintItem | `constraint_item: require_rule \| apply_rule` | Pass child |
| RequireRule | `require_rule: REQUIRE expression ELSE STRING` | RequireRule(expression, message) |
| ApplyRule | `apply_rule: APPLY IDENTIFIER` | ApplyRule(ruleset) |
| Value | `value: STRING \| value_number unit? \| boolean \| null \| array \| object` | Concrete value node |
| Array | `array: LBRACKET (value (COMMA value)*)? RBRACKET` | ArrayValue(items) |
| Object | `object: LBRACE (object_property (COMMA object_property)*)? RBRACE` | ObjectValue(entries) |
| ObjectProperty | `object_property: (PROPERTY_NAME \| STRING) COLON value` | ObjectEntry(key, value) |
| Boolean | `boolean: TRUE \| FALSE` | BooleanLiteral |
| Null | `null: NULL` | NullLiteral |
| Unit | `unit: IDENTIFIER` | Identifier on NumberLiteral.unit |
| Reference | `reference: IDENTIFIER DOT IDENTIFIER (DOT IDENTIFIER)*` | Reference(parts), at least two |
| Expression | `expression: comparison_expression` | Pass child |
| ComparisonExpression | `comparison_expression: additive_expression (comparison_operator additive_expression)?` | Child or one BinaryExpression |
| ComparisonOperator | `comparison_operator: EQ \| NE \| LT \| LE \| GT \| GE \| CONTAINS \| IN` | Operator string |
| AdditiveExpression | `additive_expression: multiplicative_expression ((PLUS \| MINUS) multiplicative_expression)*` | Left fold BinaryExpression |
| MultiplicativeExpression | `multiplicative_expression: unary_expression ((STAR \| SLASH) unary_expression)*` | Left fold BinaryExpression |
| UnaryExpression | `unary_expression: (PLUS \| MINUS)* primary_expression` | Right fold UnaryExpression |
| PrimaryExpression | `primary_expression: literal \| reference \| LPAR expression RPAR` | Child or GroupedExpression |
| Literal | `literal: STRING \| UNSIGNED_NUMBER unit? \| boolean \| null \| array` | Concrete scalar/array |

Number is a lexical class whose sign interaction requires the approved adapter policy
in section 5: `value_number: (PLUS | MINUS)? UNSIGNED_NUMBER`. A value sign must be
adjacent under the proposed lexical profile; expression signs always become unary nodes.
Do not expose these adapter rules as language revisions. The Literal row's unsigned
number must be read together with UnaryExpression, not as removing negative expressions.

### CFG-specific helper mapping (all epsilon/list helpers)

The CFG's named productions shared with EBNF map to the corresponding rows above.
The remaining CFG productions are represented as follows:

| CFG production | Lark expansion / transformation |
|---|---|
| Program -> declaration Program / eps | declaration*, source order, empty tuple |
| ModelItemList | model_item* |
| PropertyList | property* |
| ConfigItemList | config_item* |
| RequireRuleList | require_rule* |
| ConstraintItemList | constraint_item* |
| UnitOpt | unit?; absent becomes None |
| ArrayContents | `(value (COMMA value)*)?` |
| ArrayTail | `(COMMA value)*` |
| ObjectContents | `(object_property (COMMA object_property)*)?` |
| ObjectTail | `(COMMA object_property)*` |
| ReferenceTail | `(DOT IDENTIFIER)*` |
| ComparisonTail | `(comparison_operator additive_expression)?` |
| AdditiveTail | `((PLUS | MINUS) multiplicative_expression)*`, left fold |
| MultiplicativeTail | `((STAR | SLASH) unary_expression)*`, left fold |

CFG right-recursive tails encode sequences; they do not override the approved
left-associative arithmetic semantics. No helper requires a new AST class. Identifier,
String and Number map to lexical tokens/adapters; whitespace/comments are trivia.

## 4. V1 and V2 deterministic token policy

Scan complete `[A-Za-z_][A-Za-z0-9_]*` spellings, then exact-match the 14 reserved words:
Desktop, Laptop, Server, Config, Constraints, Ruleset, require, else, apply, contains,
in, true, false, null. Keyword recognition must precede property refinement and cannot
fall back to Identifier when the parser expects one. Terminal patterns must prevent
splitting `DesktopX`, `trueValue`, `inside`, etc. into keyword prefixes. Case is exact.
Neither metadata names nor hardware categories nor units are extra reserved words.
`and`, `or`, `not` are ordinary possible identifiers, not logical operators.

Proposed V2 adapter:

1. Tokenize strings/comments before examining identifier/colon sequences. Drop trivia
   from the significant stream but retain source offsets in the original text.
2. Buffer one following significant token for each non-keyword IDENTIFIER.
3. If that following token is COLON, emit PROPERTY_NAME with identical text/span.
   Otherwise emit IDENTIFIER unchanged. Never relabel reserved tokens or quoted strings.
4. Only property and unquoted-object-key rules consume PROPERTY_NAME. Unit consumes
   IDENTIFIER, so a number cannot consume the next property name as a unit.
5. Do not eagerly label every other identifier after a number as a unit. Let the
   structural parser decide from complete context (not a registry lookup).

Refinement is safe for valid frozen productions: ordinary identifier uses other than
property/object key are never immediately followed by colon in a valid derivation.
Mapping both token types back to Identifier recovers the frozen token class. For a
value followed by a property, the number ends before PROPERTY_NAME by construction.
Comments/newlines have no terminating semantics. A colon inside a string/comment is
irrelevant. In objects a comma remains mandatory; refinement cannot manufacture it.

| Fragment (in its appropriate enclosing block) | Required interpretation |
|---|---|
| `CoreCount: 8 TDP: 120 W` | Two properties; only second value has unit |
| `X: 8 /* gap */ W /* gap */ : 120` | W is next property name, even if registered as unit |
| `X: 8 W Y: 9` | First value has unit W, then Y property |
| `X: 8 UnknownUnit` | Unit-bearing value; unknown-unit error is later |
| `Config G { minSelections: 1 Basic {} }` | Basic is option name, never forced into unit position |
| `Config G { P: 1 W Basic {} }` | W is unit; Basic is option (syntactic acceptance only) |
| `{A: 8 B: 9}` as object value | Syntax error: missing comma, despite B refinement |
| `[8 W, 9]` | Two elements, first measured |
| `X: 8 true: 9` | Syntax error; true is reserved, not PROPERTY_NAME |

Without refinement, optional Unit and next Property share an Identifier prefix,
creating a local lookahead problem; that is not alone proof of two complete valid
parse trees. Identifier-before-option also needs structural lookahead, so V2 refinement
does not establish LALR conflict-freedom. Alternative for approval: leave all identifiers
unchanged and use explicit Earley full-parse selection; this offers less direct V2
diagnostic control. Do not introduce semicolons, commas, newlines as terminators, or
registry-driven tokenization to solve it.

## 5. Lexical profile: frozen rules and proposed clarifications

The baseline gives string escape support and signed integers/decimals but not a complete
lexical specification. The following choices are **approval questions**, not retroactive
claims about the frozen language. If rejected, revise this design before implementation.

| Topic | Proposed profile / rationale |
|---|---|
| Numbers | Decimal digits with optional `.` followed by digits: `[0-9]+(?:\.[0-9]+)?`; preserve leading zeros and exact spelling; no float conversion |
| Value signs | At most one contiguous + or - in a property/array/object numeric value; do not accept `--5` as a value |
| Expression signs | Separate operators; repeated unary prefixes and spaces/comments permitted by UnaryExpression |
| Exponents, .5, 5. | Not numeric literal forms under this proposal; must not silently adopt a broader common-number regex |
| Number/unit spacing | Require whitespace or comment separating numeric token and unit; `120W` and `1e3` rejected under this proposed clarification, pending approval |
| Strings | Double quotes, no raw newline/control characters; JSON-style escapes for quote, backslash, slash, b/f/n/r/t and four-hex-digit Unicode escapes |
| Unicode escapes | Decode paired surrogates to a scalar; reject isolated surrogates; preserve raw lexeme. No Python eval or Python-only escapes |
| Unknown escape | Located lexical diagnostic (the probe's permissive backslash-anything behavior is not authoritative) |
| Comments | // to line ending/EOF; /* to first */; no nesting. Markers inside strings are ordinary characters |
| Whitespace | Space, tab, CR/LF, form feed proposed; exact acceptance of other Unicode whitespace needs owner decision |
| Operators | Longest two-character comparisons before one-character comparisons; / versus comment openers distinguished |
| Encoding/BOM | API accepts str, never rewrites line endings; propose reject a leading BOM as unexpected input rather than silently stripping it |

String decoding errors are lexical errors, not domain typing. Number conversion uses
int or Decimal from original spelling; no rounding, normalization or measured algebra.
Resource-limit failures (including very long integer conversion limits) must not be
misreported as DSL syntax errors; limits/overrides require an explicit operational policy.

### Signed-number ambiguity and proposed canonical AST

The combination of signed Number and repeated unary signs permits two derivations
for `require -5 < 0 else "x"` if the lexer can emit both signed Number and MINUS+Number.
Proposal: tokenize signs separately, use unsigned primaries in expressions, and construct
UnaryExpression('-', NumberLiteral(5, lexeme='5')). In value positions, assemble
NumberLiteral(-5, lexeme='-5'). Keep arrays' elements on the Value path even inside
an expression literal. Thus `[-5]` contains a signed NumberLiteral.

This chooses one representation of the same accepted expression strings; it does not
remove unary prefixes or change precedence. Adjacency checks for value signs preserve
the proposed single-token Number spelling. Alternate approach: keep signed tokens and
explicitly normalize equivalent derivations; higher complexity and weaker diagnostics.
Approval is required for the canonical policy and unresolved lexical spacing details.

## 6. Transformer and expression contracts

- Preserve every declaration/item/property/object entry as ordered tuples; do not
  deduplicate, convert to dictionaries, inject defaults or flatten constraint blocks.
- Convert model type token to existing exact ModelType string; names/messages to
  StringLiteral with decoded value and original quoted lexeme.
- Build Identifier for category, names, reference segments, unit and unquoted keys;
  StringLiteral for quoted keys. Categories stay extensible.
- Fold additive/multiplicative sequences left; unary prefixes right. `1-2-3` yields
  `(1-2)-3`; `-+A.X` yields minus(plus(reference)). Preserve parentheses as GroupedExpression.
- Comparison/membership has at most one operator at a given expression level.
  `A.X < B.Y < C.Z` and `A.X in [1] == true` fail syntax. Parenthesized comparisons,
  e.g. `(A.X < B.Y) == true`, are permitted structurally; later typing decides validity.
- Literal arrays contain Values, not expressions: `[1+2]` is invalid but `[{K: 1}]`
  is valid. Direct object expression primaries and bare identifier expressions are invalid.
- Config groups retain mixed metadata/options in order. Option properties may encode
  ModelRef, Components objects/quantities or Category/Specifications; no mode validation.
- Ruleset requires and model ConstraintsBlock items preserve order and source spans.
  ApplyRule remains unresolved, including forward references. Multiple blocks stay distinct
  (V4); conjunction, duplicate applies and error-versus-false outcomes are later work.

## 7. Positions and diagnostics

SourceMap maps original string character offsets to SourcePosition. Use zero-based
Unicode code-point offsets, one-based line/column, exclusive end. CRLF is one line
break but two characters; LF and lone CR are each a break. Tab counts as one source
column (display caret expansion is a separate rendering concern). Never normalize
text before locating it. ASTs retain source_id, not full input buffers.

Node spans run from first syntactic token through final token: measured literal includes
unit, unary includes sign, reference includes dots, groups/blocks include delimiters.
Individual identifiers/literals retain their own spans. Program spans [0,len(text)),
including trivia; empty program has [0,0). Comments-only program still spans its full
input. Empty list nodes get their enclosing delimiters' spans, not absent Lark metadata.
Use token offsets and original source for lexemes; never rebuild string spellings.

Proposed SyntaxDiagnostic fields: code, message, span, unexpected text/token kind,
stable sorted expected DSL token labels, optional related opener location. DSLParseError
holds one diagnostic. Fail fast at the first lexical or syntactic error; no partial AST
or implicit insertion/deletion. Expected-token messages use DSL names, not Lark internals.

| Code family | Example and span policy |
|---|---|
| LEX_INVALID_CHARACTER | @ outside a string/comment; offending character |
| LEX_UNTERMINATED_STRING / COMMENT | Opening quote/comment through EOF |
| LEX_INVALID_ESCAPE / NUMBER | Invalid escape or proposed malformed spelling; offending sequence |
| SYN_UNEXPECTED_TOKEN | Missing colon, extra comma/brace, reserved identifier; unexpected token |
| SYN_UNEXPECTED_EOF | Missing closing delimiter or else message; zero-width span at len(text) |
| PARSER_AMBIGUITY / INTERNAL_TRANSFORM_ERROR | Toolchain issue with source context, not a user's semantic failure |

Wrap known Lark input exceptions into the syntax diagnostic contract. Do not catch every
exception as a syntax error: AST constructor/type bugs, resource failures and decoding
implementation mistakes must remain distinguishable. A missing catalog reference,
unknown unit, duplicate property, Quantity 0, empty ruleset, nonboolean require or
division by zero is not a parser rejection.

## 8. V3 migration plan

After approval, read the historical Titan_Workstation_Pro example from the source PDF
and create a separate migrated fixture plus a line/change provenance table. Do not
pretend the current synthetic examples are that migration. Preserve original vocabulary.
Replace direct-field option forms with ModelRef, Components or Category/Specifications;
move intrinsic fields into Specifications, preserve PriceDelta as option metadata;
add measured units to power offsets; remove component-property commas while retaining
array/object commas. Do not fabricate confirmed catalog IDs: mark fixture IDs explicitly
as test placeholders until catalog data is supplied. Syntax/AST success is the Step 4.2
claim; valid completion, selection, catalog resolution and compatibility are later claims.
Any historical intent that cannot be preserved by frozen syntax needs a documented
question, not a silent language extension. Historical PDFs and prototype stay unchanged.

## 9. Python 3.11 and approval criteria

The approval record reports independent tests on 3.13.5 and parsing with 3.11 syntax
rules, not actual 3.11 execution. Previously available local runtime was 3.15.2.
Actual Python 3.11 runtime compatibility remains unverified. After authorization,
discover a real interpreter, create an isolated environment with approved pins, install
the package and run the full suite plus grammar-resource/package smoke tests on 3.11
and an available newer version. Record sys.version and dependency versions. An absent
interpreter means the gate remains unverified; do not install one without permission.

Acceptance for future implementation:

1. Every mapping row and CFG helper traced to executable grammar and an acceptance/AST test.
2. Existing 28 tests remain passing; 21 prototype cases unchanged and separately exercised
   through the new parser with their syntax expectations and appropriate AST assertions.
3. V1 exhaustive positions, V2 boundaries, precedence/chains, nesting and spans pass the
   accompanying test plan. No registry dependency or semantic rejection in parsing.
4. All unexplained ambiguities/conflicts documented and resolved with approval; no blanket
   priority or automatic ambiguity resolution. LALR is optional, not a completion gate.
5. V3 migrated fixture/provenance syntax-tested; V4 block order preserved, no evaluator claim.
6. Actual Python 3.11 and newer-runtime results recorded; unavailable 3.11 prevents claiming
   minimum-runtime verification. Resource packaging works outside the checkout.
7. Frozen files hash-identical, except any individually approved packaging-only amendment.
   No later engines, dependency installation or commits without separate authorization.

Approval questions: parser/token refinement strategy; canonical sign representation;
the lexical clarifications in section 5; fail-fast diagnostic/API/span policy; and the
prospective package-data amendment. This document does not settle those by itself.
Design review is not a substitute for executing future conformance tests. Stop here
until the owner explicitly approves design and authorizes implementation.
