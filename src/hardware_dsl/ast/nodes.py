"""Source-oriented AST contracts for the frozen Phase 3 language.

These dataclasses store syntax, not resolved products or hardware instances.
Annotations specify construction contracts; constructors do not perform lexer,
grammar, registry, type, unit, or configuration validation. Ordered tuples keep
duplicates available for later diagnostics. Callers must supply typed children
and tuples (dataclasses do not enforce annotations at runtime).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal as TypingLiteral, TypeAlias

from hardware_dsl.source import SourceSpan


ModelType: TypeAlias = TypingLiteral["Desktop", "Laptop", "Server"]
UnaryOperator: TypeAlias = TypingLiteral["+", "-"]
BinaryOperator: TypeAlias = TypingLiteral[
    "+", "-", "*", "/", "==", "!=", "<", "<=", ">", ">=", "contains", "in"
]


@dataclass(frozen=True, slots=True, kw_only=True)
class Node:
    """Every syntax node has an explicit source location."""

    span: SourceSpan


@dataclass(frozen=True, slots=True, kw_only=True)
class Identifier(Node):
    """Unresolved spelling; reserved-word enforcement belongs to the lexer."""

    text: str


@dataclass(frozen=True, slots=True, kw_only=True)
class Literal(Node):
    """Base for scalar literals; construct one of the concrete subclasses."""


@dataclass(frozen=True, slots=True, kw_only=True)
class StringLiteral(Literal):
    value: str
    lexeme: str


@dataclass(frozen=True, slots=True, kw_only=True)
class NumberLiteral(Literal):
    """Original numeric spelling and optional unresolved unit; never float."""

    value: int | Decimal
    lexeme: str
    unit: Identifier | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class BooleanLiteral(Literal):
    value: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class NullLiteral(Literal):
    pass


@dataclass(frozen=True, slots=True, kw_only=True)
class ArrayValue(Node):
    items: tuple[Value, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class ObjectEntry(Node):
    key: Identifier | StringLiteral
    value: Value


@dataclass(frozen=True, slots=True, kw_only=True)
class ObjectValue(Node):
    entries: tuple[ObjectEntry, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class Reference(Node):
    """At least two segments in parsed syntax; no resolution during creation."""

    parts: tuple[Identifier, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class BinaryExpression(Node):
    operator: BinaryOperator
    left: Expression
    right: Expression


@dataclass(frozen=True, slots=True, kw_only=True)
class UnaryExpression(Node):
    operator: UnaryOperator
    operand: Expression


@dataclass(frozen=True, slots=True, kw_only=True)
class GroupedExpression(Node):
    """Retains the location of an explicit parenthesized expression."""

    expression: Expression


@dataclass(frozen=True, slots=True, kw_only=True)
class Property(Node):
    name: Identifier
    value: Value


@dataclass(frozen=True, slots=True, kw_only=True)
class ComponentDeclaration(Node):
    """Local syntax declaration, not a catalog model or resolved instance."""

    category: Identifier
    name: Identifier
    properties: tuple[Property, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class ConfigurationOption(Node):
    """Retains ModelRef, Components, Category/Specifications and metadata."""

    name: Identifier
    properties: tuple[Property, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class ConfigurationGroup(Node):
    name: Identifier
    items: tuple[ConfigurationItem, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class RequireRule(Node):
    expression: Expression
    message: StringLiteral


@dataclass(frozen=True, slots=True, kw_only=True)
class ApplyRule(Node):
    ruleset: Identifier


@dataclass(frozen=True, slots=True, kw_only=True)
class ConstraintsBlock(Node):
    items: tuple[ConstraintItem, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class Ruleset(Node):
    name: Identifier
    requirements: tuple[RequireRule, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class ComputerModel(Node):
    model_type: ModelType
    name: StringLiteral
    items: tuple[ModelItem, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class Program(Node):
    declarations: tuple[TopLevelDeclaration, ...] = ()


ScalarLiteral: TypeAlias = StringLiteral | NumberLiteral | BooleanLiteral | NullLiteral
Value: TypeAlias = ScalarLiteral | ArrayValue | ObjectValue
# Objects are legal inside arrays, but not as direct expression primaries.
Expression: TypeAlias = (
    ScalarLiteral | ArrayValue | Reference | BinaryExpression
    | UnaryExpression | GroupedExpression
)
ConfigurationItem: TypeAlias = Property | ConfigurationOption
ConstraintItem: TypeAlias = RequireRule | ApplyRule
ModelItem: TypeAlias = ComponentDeclaration | ConfigurationGroup | ConstraintsBlock
TopLevelDeclaration: TypeAlias = ComputerModel | Ruleset
