"""Typed AST evaluation without Python eval, catalog lookup or source mutation."""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Context, Decimal, DecimalException, Inexact, Rounded, ROUND_HALF_EVEN, localcontext
from types import MappingProxyType

from hardware_dsl.ast import nodes as ast
from hardware_dsl.configuration.references import active_views, reference_type_lookup
from hardware_dsl.domain.instances import ComponentInstance
from hardware_dsl.domain.types import TypeSpec
from hardware_dsl.domain.units import UnitRegistry, Measurement, UnitError
from hardware_dsl.source import SourceSpan
from hardware_dsl.validation.expression_types import check_expression
from hardware_dsl.validation.property_types import TypedValue
from hardware_dsl.validation.references import resolve_reference
from hardware_dsl.validation.resolution import ResolutionError


@dataclass(frozen=True, slots=True, kw_only=True)
class ConstraintDiagnostic:
    code: str
    message: str
    span: SourceSpan | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class QuantityValue:
    value: Decimal
    dimension: str
    unit: str


@dataclass(frozen=True, slots=True, kw_only=True)
class ExpressionResult:
    value: object
    type: TypeSpec | None
    diagnostics: tuple[ConstraintDiagnostic, ...] = ()
    rounded: bool = False

    @property
    def has_errors(self) -> bool:
        return bool(self.diagnostics)


class _Failure(Exception):
    def __init__(self, code, message, node):
        self.diagnostic = ConstraintDiagnostic(code=code, message=message, span=node.span)


def _equal(left, right):
    """Iterative array equality; never treat Python bool as an integer."""
    pending = [(left, right)]
    while pending:
        a, b = pending.pop()
        if a is None or b is None:
            if a is not b:
                return False
        elif isinstance(a, QuantityValue) or isinstance(b, QuantityValue):
            if not isinstance(a, QuantityValue) or not isinstance(b, QuantityValue) or a != b:
                return False
        elif isinstance(a, tuple) or isinstance(b, tuple):
            if not isinstance(a, tuple) or not isinstance(b, tuple) or len(a) != len(b):
                return False
            pending.extend(zip(a, b))
        elif type(a) is bool or type(b) is bool:
            if type(a) is not type(b) or a != b:
                return False
        elif a != b:
            return False
    return True


class _Evaluator:
    def __init__(self, instances: Sequence[ComponentInstance], units: UnitRegistry):
        self.units = units
        self.views = active_views(instances)
        self.types = reference_type_lookup(instances)
        self.instances = {i.name: i for i in instances}
        self.rounded = False

    def quantity(self, value, symbol, dimension):
        measured = self.units.normalize(value, symbol, dimension)
        self.rounded |= measured.rounded
        return QuantityValue(value=measured.value, dimension=dimension, unit=measured.unit)

    def typed_value(self, typed: TypedValue, node):
        value = typed.value
        if value is None:
            return None
        if typed.type.kind == 'quantity':
            if not isinstance(value, Measurement):
                raise _Failure('EVAL_VALUE_TYPE', 'Expected a normalized measurement', node)
            self.rounded |= value.rounded
            return self.quantity(value.value, value.unit, value.dimension)
        if typed.type.kind == 'array':
            return tuple(self.typed_value(item, node) for item in value)
        if typed.type.kind == 'object':
            return MappingProxyType({key: self.typed_value(item, node) for key, item in value.items()})
        expected = {'string': str, 'integer': int, 'decimal': Decimal, 'boolean': bool}.get(typed.type.kind)
        if expected is None or type(value) is not expected or isinstance(value, Decimal) and not value.is_finite():
            raise _Failure('EVAL_VALUE_TYPE', 'Invalid normalized property value', node)
        return value

    def reference(self, node):
        resolved = resolve_reference(node, self.views)
        properties = self.instances[resolved.instance.name].properties
        parts = [p.text for p in node.parts[1:]]
        if parts[0] == 'Specifications' and 'Specifications' not in properties:
            parts = parts[1:]
            if not parts:
                return MappingProxyType({name: self.typed_value(value, node) for name, value in properties.items()})
        typed = None
        for part in parts:
            if not isinstance(properties, Mapping) or part not in properties:
                raise _Failure('RES_PROPERTY_PATH', f'Cannot traverse typed property {part!r}', node)
            typed = properties[part]
            properties = typed.value if typed.type.kind == 'object' else None
        return self.typed_value(typed, node)

    def arithmetic(self, operator, left, right, node):
        a = left.value if isinstance(left, QuantityValue) else left
        b = right.value if isinstance(right, QuantityValue) else right
        if operator == '/' and b == 0:
            raise _Failure('EVAL_DIVISION_BY_ZERO', 'Division by zero', node.right)
        with localcontext(Context(prec=34, rounding=ROUND_HALF_EVEN)) as context:
            context.clear_flags()
            if operator == '+':
                value = a + b
            elif operator == '-':
                value = a - b
            elif operator == '*':
                value = a * b
            else:
                value = Decimal(a) / Decimal(b)
            self.rounded |= context.flags[Inexact] or context.flags[Rounded]
        if isinstance(value, Decimal) and not value.is_finite():
            raise _Failure('EVAL_NUMERIC_RANGE', 'Nonfinite arithmetic result', node)
        measured = left if isinstance(left, QuantityValue) else right if isinstance(right, QuantityValue) else None
        return QuantityValue(value=Decimal(value), dimension=measured.dimension, unit=measured.unit) if measured else value

    def evaluate(self, expression, *, require_boolean=False):
        checked = check_expression(expression, self.units, self.types, require_boolean=require_boolean)
        if checked.diagnostics or checked.deferred:
            diagnostics = tuple(ConstraintDiagnostic(code=d.code, message=d.message, span=d.span) for d in checked.diagnostics)
            if checked.deferred:
                diagnostics += (ConstraintDiagnostic(code='EVAL_UNRESOLVED_REFERENCE', message='Reference typing remains unresolved', span=expression.span),)
            return ExpressionResult(value=None, type=None, diagnostics=diagnostics)
        self.rounded = False
        values, todo = {}, [(expression, False)]
        node = expression
        try:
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
                    children = [p.value for p in node.entries]
                if not visited:
                    todo.append((node, True))
                    todo.extend((child, False) for child in reversed(children))
                    continue
                if isinstance(node, ast.Reference):
                    value = self.reference(node)
                elif isinstance(node, ast.NumberLiteral):
                    value = self.quantity(node.value, node.unit.text, self.units.get(node.unit.text).dimension) if node.unit else node.value
                elif isinstance(node, (ast.StringLiteral, ast.BooleanLiteral)):
                    value = node.value
                elif isinstance(node, ast.NullLiteral):
                    value = None
                elif isinstance(node, ast.ArrayValue):
                    value = tuple(values[id(item)] for item in node.items)
                elif isinstance(node, ast.ObjectValue):
                    entries = {}
                    for entry in node.entries:
                        key = entry.key.text if isinstance(entry.key, ast.Identifier) else entry.key.value
                        if key in entries:
                            raise _Failure('EVAL_DUPLICATE_PROPERTY', f'Duplicate object property {key!r}', entry)
                        entries[key] = values[id(entry.value)]
                    value = MappingProxyType(entries)
                elif isinstance(node, ast.GroupedExpression):
                    value = values[id(node.expression)]
                elif isinstance(node, ast.UnaryExpression):
                    original = values[id(node.operand)]
                    number = original.value if isinstance(original, QuantityValue) else original
                    with localcontext(Context(prec=34, rounding=ROUND_HALF_EVEN)) as context:
                        context.clear_flags()
                        number = +number if node.operator == '+' else -number
                        self.rounded |= context.flags[Inexact] or context.flags[Rounded]
                    value = QuantityValue(value=number, dimension=original.dimension, unit=original.unit) if isinstance(original, QuantityValue) else number
                else:
                    left, right = values[id(node.left)], values[id(node.right)]
                    op = node.operator
                    if op in ('+', '-', '*', '/'):
                        value = self.arithmetic(op, left, right, node)
                    elif op in ('==', '!='):
                        value = _equal(left, right)
                        if op == '!=':
                            value = not value
                    elif op in ('contains', 'in'):
                        collection, item = (left, right) if op == 'contains' else (right, left)
                        value = any(_equal(element, item) for element in collection)
                    else:
                        a = left.value if isinstance(left, QuantityValue) else left
                        b = right.value if isinstance(right, QuantityValue) else right
                        if op == '<': value = a < b
                        elif op == '<=': value = a <= b
                        elif op == '>': value = a > b
                        else: value = a >= b
                values[id(node)] = value
            result = values[id(expression)]
            if require_boolean and type(result) is not bool:
                raise _Failure('EVAL_REQUIRE_BOOLEAN', 'require did not evaluate to Boolean', expression)
            return ExpressionResult(value=result, type=checked.type, rounded=self.rounded)
        except _Failure as exc:
            diagnostics = (exc.diagnostic,)
        except ResolutionError as exc:
            d = exc.diagnostic
            diagnostics = (ConstraintDiagnostic(code=d.code, message=d.message, span=d.span),)
        except UnitError as exc:
            diagnostics = (ConstraintDiagnostic(code=exc.code, message=str(exc), span=node.span),)
        except DecimalException:
            diagnostics = (ConstraintDiagnostic(code='EVAL_NUMERIC_RANGE', message='Arithmetic exceeds the Decimal range', span=node.span),)
        except RecursionError:
            diagnostics = (ConstraintDiagnostic(code='EVAL_RESOURCE_LIMIT', message='Value nesting exceeds interpreter limits', span=node.span),)
        return ExpressionResult(value=None, type=None, diagnostics=diagnostics, rounded=self.rounded)


def evaluate_expression(expression: ast.Expression, instances: Sequence[ComponentInstance], *,
                        units: UnitRegistry, require_boolean: bool = False) -> ExpressionResult:
    return _Evaluator(instances, units).evaluate(expression, require_boolean=require_boolean)
