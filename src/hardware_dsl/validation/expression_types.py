"""Infer expression types without computing values or requirement outcomes."""
from dataclasses import dataclass
from collections.abc import Callable
from decimal import Decimal

from hardware_dsl.ast import nodes as ast
from hardware_dsl.domain.types import TypeSpec, STRING, INTEGER, DECIMAL, BOOLEAN, NULL, UNKNOWN, MIXED
from hardware_dsl.domain.units import UnitRegistry, UnitError
from .property_types import TypeDiagnostic, diagnostic
from .resolution import ResolutionError


@dataclass(frozen=True, slots=True, kw_only=True)
class ExpressionTyping:
    type: TypeSpec
    deferred: tuple[ast.Reference, ...]
    diagnostics: tuple[TypeDiagnostic, ...]


def compatible(left: TypeSpec, right: TypeSpec) -> bool:
    if left.kind == 'unknown' or right.kind == 'unknown':
        return True
    if left.kind == 'null' or right.kind == 'null':
        return left.kind == right.kind or (left.nullable if right.kind == 'null' else right.nullable)
    if left.kind in ('integer', 'decimal') and right.kind in ('integer', 'decimal'):
        return True
    if left.kind != right.kind or left.kind == 'mixed':
        return False
    if left.kind == 'quantity':
        return left.dimension == right.dimension
    if left.kind == 'array':
        return compatible(left.element, right.element)
    return left.kind != 'object'


def check_expression(expression: ast.Expression, units: UnitRegistry,
                     reference_type: Callable[[ast.Reference], TypeSpec] | None = None,
                     *, require_boolean: bool = False) -> ExpressionTyping:
    results, deferred, errors = {}, [], []
    todo = [(expression, False)]
    def error(node, message, code='TYPE_EXPRESSION'):
        errors.append(diagnostic(code, message, node))
        return UNKNOWN
    def numeric(type_):
        return type_.kind in ('integer', 'decimal', 'quantity') and not type_.nullable
    def scalar(type_):
        return type_.kind in ('integer', 'decimal') and not type_.nullable
    while todo:
        node, visited = todo.pop()
        children = []
        if isinstance(node, ast.BinaryExpression):
            children = [node.left, node.right]
        elif isinstance(node, ast.UnaryExpression):
            children = [node.operand]
        elif isinstance(node, ast.GroupedExpression):
            children = [node.expression]
        elif isinstance(node, ast.ArrayValue):
            children = list(node.items)
        elif isinstance(node, ast.ObjectValue):
            children = [entry.value for entry in node.entries]
        if not visited:
            todo.append((node, True))
            todo.extend((child, False) for child in reversed(children))
            continue
        if isinstance(node, ast.Reference):
            if reference_type is None:
                deferred.append(node)
                type_ = UNKNOWN
            else:
                try:
                    type_ = reference_type(node)
                    if not isinstance(type_, TypeSpec):
                        raise TypeError('reference_type must return TypeSpec')
                    if type_.kind == 'unknown':
                        deferred.append(node)
                except ResolutionError as exc:
                    d = exc.diagnostic
                    errors.append(TypeDiagnostic(code=d.code, message=d.message, span=d.span))
                    type_ = UNKNOWN
        elif isinstance(node, ast.NumberLiteral):
            if isinstance(node.value, Decimal) and not node.value.is_finite():
                type_ = error(node, 'Numeric literal must be finite', 'TYPE_NUMBER')
            elif node.unit:
                try:
                    type_ = TypeSpec(kind='quantity', dimension=units.get(node.unit.text).dimension)
                except UnitError as exc:
                    type_ = error(node, str(exc), exc.code)
            else:
                type_ = INTEGER if type(node.value) is int else DECIMAL
        elif isinstance(node, ast.StringLiteral):
            type_ = STRING
        elif isinstance(node, ast.BooleanLiteral):
            type_ = BOOLEAN
        elif isinstance(node, ast.NullLiteral):
            type_ = NULL
        elif isinstance(node, ast.ObjectValue):
            type_ = TypeSpec(kind='object')
        elif isinstance(node, ast.ArrayValue):
            element = UNKNOWN
            for item in node.items:
                item_type = results[id(item)]
                if element.kind == 'unknown':
                    element = item_type
                elif not compatible(element, item_type):
                    element = MIXED
                elif element.kind == 'integer' and item_type.kind == 'decimal':
                    element = DECIMAL
            type_ = TypeSpec(kind='array', element=element)
        elif isinstance(node, ast.GroupedExpression):
            type_ = results[id(node.expression)]
        elif isinstance(node, ast.UnaryExpression):
            operand = results[id(node.operand)]
            type_ = operand if operand.kind == 'unknown' or numeric(operand) else error(node, 'Unary sign requires a number')
        elif isinstance(node, ast.BinaryExpression):
            left, right = results[id(node.left)], results[id(node.right)]
            op = node.operator
            if left.kind == 'unknown' or right.kind == 'unknown':
                # Known wrong operands must not be hidden by an unresolved sibling.
                if op in ('+', '-', '*', '/', '<', '<=', '>', '>=') and any(
                    t.kind != 'unknown' and not numeric(t) for t in (left, right)):
                    type_ = error(node, 'Numeric operator has a nonnumeric operand')
                elif op in ('contains', 'in') and (left if op == 'contains' else right).kind not in ('array', 'unknown'):
                    type_ = error(node, 'Membership requires an array')
                else:
                    type_ = UNKNOWN
            elif op in ('+', '-'):
                type_ = (left if left.kind == 'quantity' or (left.kind == right.kind == 'integer') else DECIMAL) if (
                    numeric(left) and numeric(right) and compatible(left, right)) else error(node, 'Addition/subtraction needs compatible numeric dimensions')
            elif op in ('*', '/'):
                if scalar(left) and scalar(right):
                    type_ = INTEGER if op == '*' and left.kind == right.kind == 'integer' else DECIMAL
                elif left.kind == 'quantity' and not left.nullable and scalar(right):
                    type_ = left
                elif op == '*' and scalar(left) and right.kind == 'quantity' and not right.nullable:
                    type_ = right
                else:
                    type_ = error(node, 'Only scalar arithmetic and quantity scaling are supported')
            elif op in ('<', '<=', '>', '>='):
                type_ = BOOLEAN if numeric(left) and numeric(right) and compatible(left, right) else error(node, 'Ordering needs compatible numeric dimensions')
            elif op in ('==', '!='):
                type_ = BOOLEAN if compatible(left, right) else error(node, 'Equality operands are incompatible')
            elif op in ('contains', 'in'):
                collection, item = (left, right) if op == 'contains' else (right, left)
                type_ = BOOLEAN if collection.kind == 'array' and not collection.nullable and compatible(collection.element, item) else error(node, 'Membership needs an array and compatible item')
            else:
                type_ = error(node, f'Unsupported operator {op!r}')
        else:
            type_ = error(node, 'Unsupported expression node')
        results[id(node)] = type_
    result = results[id(expression)]
    if require_boolean and result.kind != 'unknown' and (result.kind != 'boolean' or result.nullable):
        errors.append(diagnostic('TYPE_REQUIRE_BOOLEAN', 'require must have Boolean type', expression))
    return ExpressionTyping(type=result, deferred=tuple(deferred), diagnostics=tuple(errors))
