**Current status: COMPLETE AND APPROVED.** See `STEP_4_2_APPROVAL_RECORD.md` (2026-11-18), which supersedes earlier awaiting-review text below. No separate freeze action is recorded.

# Step 4.2 — Lexer and parser implementation

**Status: IMPLEMENTED — AWAITING INDEPENDENT REVIEW AND APPROVAL**

Date: 2026-11-17. Not frozen. Step 4.3 has not begun.

## Authorization and boundaries

The owner's implementation instruction approved Earley with explicit ambiguity,
deterministic tokens/property refinement, canonical signs, design section 5's lexical
profile, structured fail-fast diagnostics/spans and the narrow .lark packaging addition.
The design and test-plan files retain their historical proposal headings; this record
describes their authorized implementation. Frozen EBNF/CFG and AST contracts are unchanged.

The parser performs no category/unit registry lookup, ModelRef resolution, schema/type
validation, selection/materialization, hardware compatibility evaluation or MongoDB access.
It constructs existing Step 4.1 dataclasses. Syntax acceptance is not configuration validity.

## Usage

Use the existing isolated environment; development setup remains in README.md.

```python
from pathlib import Path
from hardware_dsl.parser import parse_program, DSLParseError

path = Path("tests/fixtures/migrated/titan_workstation_pro.dsl")
try:
    program = parse_program(path.read_text(encoding="utf-8"), source_id=str(path))
    print(len(program.declarations))  # 2: Ruleset, ComputerModel
except DSLParseError as error:
    diagnostic = error.diagnostic
    print(diagnostic.code, diagnostic.span.start.line, diagnostic.span.start.column)
    print(diagnostic.message, diagnostic.expected)
```

The public `parse_program(text: str, *, source_id: str) -> Program` accepts decoded
text, not a filename. No partial AST is returned on failure. A caller requiring original
CRLF offsets should read with newline translation disabled before passing the string.
The parser never rewrites its input. `HardwareDSLParser` supports explicit reusable
instances; the convenience function caches one grammar construction.

## Modules

| Module | Implemented responsibility |
|---|---|
| lexer/tokens.py | Exact 14-keyword map and stable diagnostic labels |
| lexer/boundaries.py | Lark basic-lexer postprocessing, exact keyword classification, V2 property refinement, adjacency checks |
| lexer/literals.py | JSON-style string decoding, surrogate rejection, exact int/Decimal conversion |
| parser/phase3.lark | Executable translation of approved structures and expression tiers |
| parser/locations.py | Original-character offset to SourcePosition/SourceSpan mapping |
| parser/transformer.py | Iterative postorder conversion into existing AST nodes |
| parser/diagnostics.py | SyntaxDiagnostic, DSLParseError, ParserAmbiguityError, ParserResourceError |
| parser/api.py, parser/__init__.py | Public facade, grammar resource loading and error boundary |

`pyproject.toml` only gains package-data inclusion for hardware_dsl.parser/*.lark.
Dependency pins, Python minimum and package version are unchanged. The root package's
original Step 4.1 docstring is historical; the supported parser lives in hardware_dsl.parser.

## Grammar translation and AST contracts

The production-by-production and CFG-helper mapping remains in design section 3.
The executable grammar uses the same rule names. Additional wrapper rules `string`,
`value_number`, `value_quantity`, `expression_quantity` and `grouped_expression` only
implement literal conversion, canonical signs and GroupedExpression preservation.
EBNF repetitions/CFG list tails become ordered tuples, never dictionaries. Empty
rulesets/config groups, repeated properties and repeated Constraints blocks survive.

Value permits objects; expression primaries do not, although array values may contain
objects. References require at least two identifiers. Rulesets admit only require rules.
Comparison/membership permits one operator at each expression level; parenthesized
comparisons remain valid. Arithmetic folds left, unary prefixes fold right. No logical
operators are added; and/or/not can still be ordinary identifiers.

Numbers in Value positions may have one contiguous sign; expression signs are UnaryExpression
nodes over unsigned NumberLiteral. Array contents use Value even within expressions.
Original numeric spelling and optional unresolved unit are retained. Decimal construction
does not use floats or round values. No selection defaults or category lists are embedded.

## Lexical profile and diagnostics

- Exact reserved spellings are classified after scanning a complete identifier. Prefixes
  and case variants remain identifiers; no contextual fallback admits reserved identifiers.
- An identifier before a significant colon becomes PROPERTY_NAME. A unit cannot consume
  it. Other identifiers remain available to Earley to distinguish units from following options.
- Comments/whitespace separate numeric tokens from unit identifiers. 120W, 1e3, .5 and
  5. are rejected under the owner-approved lexical profile. Unknown separated units parse.
- Strings support JSON-style escapes, Unicode surrogate pairs, no raw controls/newlines,
  no isolated surrogates. Raw quoted lexemes are retained. Comments do not act inside strings.
- // comments end at newline/EOF; block comments end at the first */ without nesting.
  Accepted whitespace is space, tab, CR, LF and form feed. Other Unicode whitespace and
  a leading BOM are rejected, rather than implicitly added through a broad regex.
- SyntaxDiagnostic contains code/message/span/unexpected text and stable sorted expected
  DSL token labels. Malformed input fails fast without recovery or a partial AST. Lookahead
  defers later lexical failures so an earlier unexpected token can be reported first.
- Source positions are Unicode character offsets (not bytes), with half-open ranges,
  one-based lines/columns, CRLF as one line break/two characters and tabs as one column.
  Program spans the full input; child nodes span their syntactic tokens, including delimiters.
- Unexplained `_ambig` trees raise ParserAmbiguityError with alternative trees; no automatic
  ambiguity selection is used. Numeric interpreter limits and recursion limits raise a
  separate ParserResourceError. Other unexpected programming exceptions are not relabeled
  as invalid DSL or false compatibility results.

## V1–V4 and migration

V1 tests parameterize all keywords across identifier contexts. One design-test correction
is necessary: `Desktop "D" { Config Main {} }` is a legitimate ConfigurationGroup,
not an illegal component category. The test asserts its node type; it must not reject
the frozen grammar. A token-offset expectation was also corrected from 27 to 24.

V2 tests cover adjacent properties, comments/newlines, unit-named properties, unknown
units, nested values and options following numeric group metadata. No comma/terminator
is inserted. V4 preserves separate blocks, item order, duplicate applies and forward
references; conjunction and error-versus-false evaluation remain later engine obligations.

V3 fixture: tests/fixtures/migrated/titan_workstation_pro.dsl. Original pages 7-9 of
references/Language Interface.pdf were extracted and visually checked using existing
bundled PDF tools. PROVENANCE.md records option conversion to Category/Specifications,
units, PriceDelta preservation and retained names/messages. Inline mode avoids inventing
catalog IDs. This is a syntax migration, not a complete validated workstation build.

## Assessment and remaining limits

The implementation is a suitable review candidate: the public API is small, parsing is
separate from domain validation, frozen AST contracts are reused, and error/position
behavior has executable evidence. No unexplained ambiguity was observed in the current
suite; that is not a proof that the entire language is unambiguous or equivalent.

The follow-up verifies all 398 tests on Python 3.11.9 and Python 3.15.2. Bounded resource
probes now expose large-input memory concerns; see STEP_4_2_RUNTIME_RESOURCE_REVIEW.md.
No language-level depth/size limit or timeout has been invented.
Existing interpreter resource limits remain operational limits. LALR analysis is deferred,
not required for this implementation. No static type checker/linter or transitive lockfile
was added. Literal classes still rely on the frozen constructor annotations; the parser
is responsible for creating well-formed structures. Domain registration, profiles,
selection/name resolution and runtime constraint behavior belong to later approved steps.

Independent review should focus on lexical edge cases, the V2 refinement, diagnostic
ordering/spans and resource behavior. The actual Python 3.11.9 run verifies the tested
minimum-runtime configuration, not every patch/platform combination. Do not freeze
this step or start Step 4.3 without owner approval.
# Approved bounded-execution follow-up

The owner subsequently authorized the resource policy and its enforcement design.
A separate `hardware_dsl.execution.parse_program_bounded` service is implemented;
the parser described below remains unchanged. See
`STEP_4_2_BOUNDED_EXECUTION_IMPLEMENTATION.md` and
`STEP_4_2_BOUNDED_EXECUTION_VERIFICATION.md` for scope, runtime evidence and limits.
Step 4.2 remains IMPLEMENTED - AWAITING INDEPENDENT REVIEW AND APPROVAL.

