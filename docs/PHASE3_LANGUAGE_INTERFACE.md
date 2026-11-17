# Computer Hardware DSL — Consolidated Language Interface Specification

**Version:** 1.0  
**Status:** APPROVED AND FROZEN  
**Phase:** 3 — Language Interface Design (Steps 3.1–3.6)  
**Sources:** `references/Language Interface.pdf` and `references/DSL_Domain_Modeling.pdf`  
**Grammar companions:** `grammar/phase3.ebnf` and `grammar/phase3.cfg`.

## 1. Scope and design principles

The language is a declarative, structured, hierarchical (JSON-like but not JSON) DSL for describing computers, installed components, configuration options, and compatibility requirements. The grammar establishes syntax; the external Python engine handles catalog lookup, typing, component materialization, completion profiles, and compatibility.

The approved domain distinguishes the `ComponentCategory`, reusable `ComponentModel`, and per-computer `ComponentInstance`. New categories and properties should be registered as data, not enumerated as new lexer keywords. Server is syntactically supported but requires a server completion profile before full semantic validation.

Original source examples are historical inputs. For conflicts, the expressly approved Phase 3 baseline prevails; migrate historical examples rather than silently changing the frozen language.

## 2. Lexical design (Step 3.1)

| Family | Approved specification |
|---|---|
| Keywords | `Desktop`, `Laptop`, `Server`, `Config`, `Constraints`, `Ruleset`, `require`, `else`, `apply`, `contains`, `in`, `true`, `false`, `null` |
| Identifier | `[A-Za-z_][A-Za-z0-9_]*`, excluding reserved keywords |
| String | Double-quoted with escape support |
| Numbers | Integers and decimals, with signed numeric values supported |
| Fundamental values | String, Integer, Decimal, Boolean, Array, Object, Null |
| Delimiters | `{ } [ ] ( ) : , .` |
| Arithmetic | `+ - * /` |
| Comparison | `== != < <= > >=` |
| Membership | `contains`, `in` |
| Comments | `// ...` and `/* ... */` |
| Units | Numeric value followed by registered unit identifier, e.g. `125 W` |
| Sensitivity | Keywords and identifiers are case-sensitive |
| Whitespace | Insignificant except inside strings and to separate tokens |

Newlines do not terminate property statements. No comma is required or allowed between ordinary component-level property declarations under the frozen structural grammar. Arrays and nested object values use commas.

## 3. Complete consolidated EBNF (Steps 3.2–3.5)

The following is the frozen formal grammar. EBNF uses `{X}` for repetition, `[X]` for optional, and `|` for alternatives. `Identifier`, `String`, and `Number` are lexer token classes.

```ebnf
(* Computer Hardware DSL — Phase 3 Approved Structural + Expression Grammar *)
(* EBNF specification, frozen 2026-11-17. Token classes: Identifier, String, Number. *)
(* Identifiers and registered units are checked by the lexer and semantic validator. *)

Program = { TopLevelDeclaration } ;
TopLevelDeclaration = Ruleset | ComputerModel ;

ComputerModel = ModelType, String, "{", { ModelItem }, "}" ;
ModelType = "Desktop" | "Laptop" | "Server" ;
ModelItem = Component | ConfigGroup | ConstraintsBlock ;

Component = Identifier, Identifier, "{", { Property }, "}" ;
Property = Identifier, ":", Value ;

ConfigGroup = "Config", Identifier, "{", { ConfigItem }, "}" ;
ConfigItem = Property | ConfigOption ;
ConfigOption = Identifier, "{", { Property }, "}" ;

Ruleset = "Ruleset", Identifier, "{", { RequireRule }, "}" ;
ConstraintsBlock = "Constraints", "{", { ConstraintItem }, "}" ;
ConstraintItem = RequireRule | ApplyRule ;
RequireRule = "require", Expression, "else", String ;
ApplyRule = "apply", Identifier ;

Value = String | Number, [ Unit ] | Boolean | Null | Array | Object ;
Array = "[", [ Value, { ",", Value } ], "]" ;
Object = "{", [ ObjectProperty, { ",", ObjectProperty } ], "}" ;
ObjectProperty = ( Identifier | String ), ":", Value ;
Boolean = "true" | "false" ;
Null = "null" ;
Unit = Identifier ;

Reference = Identifier, ".", Identifier, { ".", Identifier } ;

Expression = ComparisonExpression ;
ComparisonExpression = AdditiveExpression,
                       [ ComparisonOperator, AdditiveExpression ] ;
ComparisonOperator = "==" | "!=" | "<" | "<=" | ">" | ">="
                   | "contains" | "in" ;
AdditiveExpression = MultiplicativeExpression,
                     { ( "+" | "-" ), MultiplicativeExpression } ;
MultiplicativeExpression = UnaryExpression,
                           { ( "*" | "/" ), UnaryExpression } ;
UnaryExpression = { "+" | "-" }, PrimaryExpression ;
PrimaryExpression = Literal | Reference | "(", Expression, ")" ;
Literal = String | Number, [ Unit ] | Boolean | Null | Array ;

(* Semantic validation is separate from syntax. Examples: no empty rulesets,
   no empty configuration groups, valid registered unit, valid catalog ID,
   no duplicate identifiers, minSelections/maxSelections, Quantity > 0. *)
```

## 4. Complete consolidated CFG (Steps 3.2–3.5)

Define `G = (N, Σ, P, S)`, where the start symbol `S = Program`; `N` comprises the nonterminals occurring on the left side below; `P` is the production set; and `Σ` contains the lexer token classes and quoted terminals used below. `eps` is the empty string (ε).

```text
# Computer Hardware DSL — Phase 3 Approved CFG
# G = (N, Sigma, P, Program); eps = empty string.
# Identifier, String, and Number are lexer token classes.
# EBNF and CFG represent the same intended structural language.

Program -> TopLevelDeclaration Program | eps
TopLevelDeclaration -> Ruleset | ComputerModel

ComputerModel -> ModelType String "{" ModelItemList "}"
ModelType -> "Desktop" | "Laptop" | "Server"
ModelItemList -> ModelItem ModelItemList | eps
ModelItem -> Component | ConfigGroup | ConstraintsBlock

Component -> Identifier Identifier "{" PropertyList "}"
PropertyList -> Property PropertyList | eps
Property -> Identifier ":" Value

ConfigGroup -> "Config" Identifier "{" ConfigItemList "}"
ConfigItemList -> ConfigItem ConfigItemList | eps
ConfigItem -> Property | ConfigOption
ConfigOption -> Identifier "{" PropertyList "}"

Ruleset -> "Ruleset" Identifier "{" RequireRuleList "}"
RequireRuleList -> RequireRule RequireRuleList | eps
ConstraintsBlock -> "Constraints" "{" ConstraintItemList "}"
ConstraintItemList -> ConstraintItem ConstraintItemList | eps
ConstraintItem -> RequireRule | ApplyRule
RequireRule -> "require" Expression "else" String
ApplyRule -> "apply" Identifier

Value -> String | Number UnitOpt | Boolean | Null | Array | Object
UnitOpt -> Unit | eps
Unit -> Identifier
Boolean -> "true" | "false"
Null -> "null"
Array -> "[" ArrayContents "]"
ArrayContents -> Value ArrayTail | eps
ArrayTail -> "," Value ArrayTail | eps
Object -> "{" ObjectContents "}"
ObjectContents -> ObjectProperty ObjectTail | eps
ObjectTail -> "," ObjectProperty ObjectTail | eps
ObjectProperty -> Identifier ":" Value | String ":" Value

Reference -> Identifier "." Identifier ReferenceTail
ReferenceTail -> "." Identifier ReferenceTail | eps

Expression -> ComparisonExpression
ComparisonExpression -> AdditiveExpression ComparisonTail
ComparisonTail -> ComparisonOperator AdditiveExpression | eps
ComparisonOperator -> "==" | "!=" | "<" | "<=" | ">" | ">=" | "contains" | "in"
AdditiveExpression -> MultiplicativeExpression AdditiveTail
AdditiveTail -> "+" MultiplicativeExpression AdditiveTail
              | "-" MultiplicativeExpression AdditiveTail | eps
MultiplicativeExpression -> UnaryExpression MultiplicativeTail
MultiplicativeTail -> "*" UnaryExpression MultiplicativeTail
                    | "/" UnaryExpression MultiplicativeTail | eps
UnaryExpression -> "+" UnaryExpression | "-" UnaryExpression | PrimaryExpression
PrimaryExpression -> Literal | Reference | "(" Expression ")"
Literal -> String | Number UnitOpt | Boolean | Null | Array

# Frozen semantic rules: multiple require statements jointly must pass;
# multiple Constraints blocks jointly apply; failed requirements differ from
# semantic errors; no chained comparisons; category identifiers are extensible.
```

**Equivalence:** EBNF repetitions are CFG recursive list productions with `eps`; EBNF optionals are alternatives with `eps`. EBNF `{ '+' | '-' }` for unary prefixes is represented by right-recursive unary CFG rules. The CFG and EBNF specify the same intended accepted structures, though comprehensive equivalence proofs and executable conformance tests remain outstanding.

## 5. Names, scopes, and references (Step 3.3)

- Computer model names are unique within the program; ruleset names are unique among rulesets.
- Component instance names are unique within a computer model; configuration group names are unique within their computer model; option names are unique in their group.
- Property names may not be repeated within a declaring block.
- Catalog IDs are stable and globally unique in the repository.
- `ModelRef: "cpu-2001"` is a metadata property referencing a catalog `ComponentModel`; `ModelRef` is NOT a reserved keyword.
- Inline component declarations are model-local definitions and do not automatically persist in the global catalog.
- Catalog specifications cannot be silently overwritten inline.
- `MainCPU.Socket` refers to a named active instance; `CPU.Socket` is a category alias ONLY when the currently selected configuration contains one unambiguous applicable CPU instance.
- Nested qualified paths are supported structurally, e.g. `MainCPU.Specifications.Socket`.
- Two-stage semantic resolution: collect top-level declarations, then resolve catalog, ruleset, instance, and property references.

## 6. Expressions and constraints (Step 3.4)

Precedence from highest to lowest: parenthesized primary expressions; prefix unary `+`/`-`; `*`/`/`; `+`/`-`; comparison and membership. Multiplicative and additive operators associate left-to-right. Comparison/membership is non-associative (`a < b < c` is invalid).

Every `require Expression else "message"` must evaluate to Boolean. `false` reports the declared message; undefined names, type mismatches, incompatible units, or division by zero produce semantic errors instead of ordinary false results. Every applicable requirement must pass; `apply RulesetName` imports a reusable ruleset.

Arithmetic supports number calculations and scaling measured values by unitless numbers. Addition/subtraction and numeric ordering require compatible units; general compound-unit algebra is not part of this baseline. Bare numbers in expressions are unitless scalars; measured offsets use units, e.g. `100 W`. For typed property assignments, omitted units may be interpreted using the registered canonical unit. Preserve original measurements alongside normalized values.

`contains` is `Collection contains Item` and `in` is `Item in Collection`; arrays are the initially supported collection type. No logical `and`, `or`, or `not` keywords were approved.

## 7. Configuration semantics (Step 3.5)

A configuration group `Config GroupName { ... }` includes options and selection metadata. The group name is not necessarily a hardware category. `minSelections` and `maxSelections` default to `1`, satisfy `0 <= minSelections <= maxSelections <= numberOfOptions`, and selected options must meet these bounds.

Configuration option modes (exactly one mode per option):

1. Single catalog reference via `ModelRef`.
2. Bundle via `Components: [ { ModelRef: ..., Quantity: ..., Instance... }, ...]`.
3. Inline component definition via `Category` + `Specifications`.

Option-level `PriceDelta` is pricing metadata, not intrinsic component hardware specification. `Quantity` is a positive integer, default `1`. `Instance` gives an explicit instance name; `InstancePrefix` names a deterministic series such as `RAM_1`, `RAM_2`. Generated names must not collide with fixed hardware or other selected options. A selected option cannot silently overwrite fixed components. An omitted instance name is valid only if a unique deterministic target can be generated.

Selecting options materializes component instances and the resulting configuration is validated against group selection bounds, the computer-type completion profile, and all applicable constraints.

### Example: configuration bundle

```text
Desktop "Sample_PC" {
    Config MemoryUpgrade {
        minSelections: 1
        maxSelections: 1
        DualChannel {
            Components: [
                { ModelRef: "ram-ddr5-16gb", InstancePrefix: "RAM", Quantity: 2 }
            ]
            PriceDelta: 40
        }
    }
}
```

This example is structurally representative, not a fully validated model because the referenced catalog product and completion profile are not supplied.

## 8. Verification and closure (Step 3.6)

The approved verification resolutions V1–V4 cover reserved-word exclusion, deterministic numeric-unit parsing, migration of historical workstation examples, and conjunction of multiple `Constraints` blocks.

The prototype used a Lark Earley parser for 21 representative syntax cases and observed 21 matching expectations. Its source is included in `prototype/step36_grammar_probe.py`. The temporary parser is NOT the production implementation and does not validate hardware semantics. See `docs/STEP_3_6_VERIFICATION.md`.

## 9. Explicit semantic checks outside CFG

- Registered component categories and property definitions.
- Catalog ID resolution and manufacturer/category relationships.
- No duplicate names in approved scopes; no ambiguous category aliases.
- No empty rulesets, configuration groups, or options with zero component models.
- Valid selection bounds, nonempty bundles, positive quantities.
- Structural integrity, type checking, and unit normalization.
- Draft versus completed configuration profiles (Desktop/Laptop/Server as defined).
- Graphics capability and software/hardware classification.
- Applied constraints and aggregated requirement failures.

## 10. Freeze record

| Step | Topic | Status |
|---|---|---|
| 3.1 | Lexical design | Approved and frozen |
| 3.2 | Structural grammar | Approved and frozen |
| 3.3 | Names, scopes, references | Approved and frozen |
| 3.4 | Expressions and constraints | Approved and frozen |
| 3.5 | Configuration syntax | Approved and frozen |
| 3.6 | Verification (V1–V4) | Approved and frozen |

**PHASE 3: APPROVED AND FROZEN.** All implementation work follows the later Phase 4 approval gates.
