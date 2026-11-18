# Step 4.1 — AST contracts

Status: IMPLEMENTED FOR REVIEW, NOT FROZEN.

All nodes are frozen, slotted, keyword-only dataclasses. Ordered tuples retain duplicate
evidence. Constructors store data; they do not perform lexical, grammar, catalog, type,
unit or configuration validation. Python does not enforce annotations at runtime:
callers must supply declared types and tuples. Passing mutable objects against the
annotations defeats the intended immutability.

## Source information

Every Node requires a SourceSpan. Identifiers, values and object entries also carry
spans. SourceSpan has source_id, start and end SourcePositions. Offsets count Unicode
characters, are zero-based, and end is exclusive. Lines/columns are one-based. Empty
ranges are allowed. Negative offsets, nonpositive coordinates, empty source IDs and
reversed endpoints are rejected. The future source provider must ensure coordinates
match actual source text; AST nodes do not read files or store full source buffers.

## Class inventory

| Class | Fields beyond span |
|---|---|
| Node | Common source-aware base |
| Identifier | text: str |
| Literal | Scalar base; use concrete subclasses |
| StringLiteral | value: str, lexeme: str (original quoted spelling) |
| NumberLiteral | value: int or Decimal, lexeme: str (numeric spelling), unit: Identifier or None |
| BooleanLiteral | value: bool |
| NullLiteral | None |
| ArrayValue | items: tuple of Value |
| ObjectEntry | key: Identifier or StringLiteral, value: Value |
| ObjectValue | entries: tuple of ObjectEntry |
| Reference | parts: tuple of Identifier; parsed references require at least two |
| BinaryExpression | operator, left: Expression, right: Expression |
| UnaryExpression | operator, operand: Expression |
| GroupedExpression | expression: Expression |
| Property | name: Identifier, value: Value |
| ComponentDeclaration | category: Identifier, name: Identifier, properties |
| ConfigurationOption | name: Identifier, properties |
| ConfigurationGroup | name: Identifier, items: Property or ConfigurationOption |
| RequireRule | expression: Expression, message: StringLiteral |
| ApplyRule | ruleset: Identifier |
| ConstraintsBlock | items: RequireRule or ApplyRule |
| Ruleset | name: Identifier, requirements: RequireRule tuple |
| ComputerModel | model_type: Desktop/Laptop/Server, name: StringLiteral, items |
| Program | declarations: ComputerModel or Ruleset tuple |

Value includes concrete scalars, arrays and objects. Expression includes concrete
scalars, arrays, references, binary/unary expressions and groups. Direct objects are
excluded from Expression, but arrays can contain objects. Literal's generic base is
excluded from both unions. ModelItem and other aliases mirror the frozen productions.

Unary operators are + and -. Binary operators are +, -, *, /, ==, !=, <, <=, >, >=,
contains and in. The future parser must construct left-nested arithmetic for left
associativity and reject chained comparisons; constructors do not enforce precedence.

## Domain separation

ModelRef remains a property with a string value, not a catalog entity. Components
bundles use arrays of objects. Category/Specifications use ordinary properties and
object values. Quantity, Instance, InstancePrefix, PriceDelta, minSelections and
maxSelections remain metadata. No inferred defaults are inserted into the source AST.
Mode validation, positive quantity checks and instance materialization happen later.

Unknown categories/units, duplicate properties, empty groups/rulesets, and zero
quantities remain representable for semantic diagnostics. NumberLiteral preserves
original numeric spelling and unresolved units; Decimal avoids binary float conversion.
Arithmetic precision/rounding is still undecided. Multiple constraint blocks and
forward applies retain source order. No resolution, evaluation or persistence occurs.

## Example

```python
from hardware_dsl.ast.nodes import Identifier, NumberLiteral, Property
from hardware_dsl.source import SourcePosition, SourceSpan

# Source text: TDP: 120 W
def span(start, end):
    return SourceSpan(
        source_id="example.dsl",
        start=SourcePosition(offset=start, line=1, column=start + 1),
        end=SourcePosition(offset=end, line=1, column=end + 1),
    )

tdp = Property(
    name=Identifier(text="TDP", span=span(0, 3)),
    value=NumberLiteral(
        value=120, lexeme="120", span=span(5, 10),
        unit=Identifier(text="W", span=span(9, 10)),
    ),
    span=span(0, 10),
)
```

This constructs syntax data only; it does not parse or establish unit validity.
