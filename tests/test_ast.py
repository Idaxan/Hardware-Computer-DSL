"""AST contracts, deliberately independent of any parser or catalog."""

from dataclasses import FrozenInstanceError, fields, is_dataclass
from decimal import Decimal
import inspect
from typing import get_args, get_type_hints

import pytest

from hardware_dsl.ast import nodes as ast
from hardware_dsl.source import SourcePosition, SourceSpan


@pytest.fixture
def span():
    return SourceSpan(
        source_id="fixture.dsl",
        start=SourcePosition(offset=0, line=1, column=1),
        end=SourcePosition(offset=10, line=1, column=11),
    )


def identifier(text, span):
    return ast.Identifier(text=text, span=span)


def string(value, span):
    return ast.StringLiteral(value=value, lexeme=f'"{value}"', span=span)


def prop(name, value, span):
    return ast.Property(name=identifier(name, span), value=value, span=span)


def test_nodes_are_frozen_source_aware_dataclasses(span):
    for _, cls in inspect.getmembers(ast, inspect.isclass):
        if issubclass(cls, ast.Node):
            assert is_dataclass(cls)
            assert cls.__dataclass_params__.frozen
            assert "span" in {field.name for field in fields(cls)}
            assert get_type_hints(cls)  # Recursive annotations all resolve.
    node = identifier("CPU", span)
    with pytest.raises(FrozenInstanceError):
        node.text = "GPU"
    assert not hasattr(node, "__dict__")


def test_measurements_preserve_spelling_and_unknown_units(span):
    value = ast.NumberLiteral(
        value=Decimal("1.200"), lexeme="+1.200",
        unit=identifier("FutureUnit", span), span=span,
    )
    assert value.value.as_tuple().exponent == -3
    assert value.lexeme == "+1.200"
    assert value.unit.text == "FutureUnit"
    assert ast.NumberLiteral(value=8, lexeme="8", span=span).unit is None


def test_properties_keep_duplicates_and_extensible_categories(span):
    first = prop("Quantity", ast.NumberLiteral(value=0, lexeme="0", span=span), span)
    second = prop("Quantity", ast.NumberLiteral(value=2, lexeme="2", span=span), span)
    component = ast.ComponentDeclaration(
        category=identifier("FutureAccelerator", span), name=identifier("A", span),
        properties=(first, second), span=span,
    )
    assert component.properties == (first, second)
    assert component.properties[0].value.value == 0  # Semantic validation is later.
    assert component.category.text == "FutureAccelerator"


@pytest.mark.parametrize("mode", ["catalog", "bundle", "inline"])
def test_configuration_modes_retain_metadata(mode, span):
    model_ref = prop("ModelRef", string("ram-001", span), span)
    if mode == "catalog":
        properties = (model_ref,)
    elif mode == "bundle":
        entries = (
            ast.ObjectEntry(key=model_ref.name, value=model_ref.value, span=span),
            ast.ObjectEntry(key=identifier("Quantity", span),
                            value=ast.NumberLiteral(value=2, lexeme="2", span=span), span=span),
            ast.ObjectEntry(key=identifier("InstancePrefix", span), value=string("RAM", span), span=span),
        )
        properties = (prop("Components", ast.ArrayValue(
            items=(ast.ObjectValue(entries=entries, span=span),), span=span), span),)
    else:
        properties = (
            prop("Category", string("CPU", span), span),
            prop("Specifications", ast.ObjectValue(entries=(ast.ObjectEntry(
                key=identifier("Socket", span), value=string("AM5", span), span=span,
            ),), span=span), span),
        )
    option = ast.ConfigurationOption(name=identifier("Upgrade", span), properties=properties, span=span)
    minimum = prop("minSelections", ast.NumberLiteral(value=1, lexeme="1", span=span), span)
    maximum = prop("maxSelections", ast.NumberLiteral(value=1, lexeme="1", span=span), span)
    group = ast.ConfigurationGroup(name=identifier("Choices", span), items=(minimum, option, maximum), span=span)
    assert group.items == (minimum, option, maximum)
    assert option.properties == properties


def test_nested_objects_keep_quoted_keys_and_duplicate_entries(span):
    entry = ast.ObjectEntry(key=string("true", span), value=ast.NullLiteral(span=span), span=span)
    obj = ast.ObjectValue(entries=(entry, entry), span=span)
    array = ast.ArrayValue(items=(obj, ast.BooleanLiteral(value=True, span=span)), span=span)
    assert array.items[0].entries == (entry, entry)
    assert ast.ObjectValue in get_args(ast.Value)
    assert ast.ObjectValue not in get_args(ast.Expression)
    assert ast.ArrayValue in get_args(ast.Expression)


def test_expression_tree_and_multiple_constraints_preserve_order(span):
    ref = ast.Reference(parts=tuple(identifier(p, span) for p in ("MainCPU", "Specifications", "TDP")), span=span)
    offset = ast.NumberLiteral(value=100, lexeme="100", unit=identifier("W", span), span=span)
    addition = ast.BinaryExpression(operator="+", left=ref, right=offset, span=span)
    grouped = ast.GroupedExpression(expression=addition, span=span)
    unary = ast.UnaryExpression(operator="-", operand=grouped, span=span)
    require = ast.RequireRule(expression=ast.BinaryExpression(
        operator=">", left=addition, right=unary, span=span,
    ), message=string("Power", span), span=span)
    apply = ast.ApplyRule(ruleset=identifier("Safety", span), span=span)
    blocks = (ast.ConstraintsBlock(items=(apply,), span=span),
              ast.ConstraintsBlock(items=(require,), span=span))
    model = ast.ComputerModel(model_type="Desktop", name=string("D", span), items=blocks, span=span)
    ruleset = ast.Ruleset(name=apply.ruleset, requirements=(require,), span=span)
    program = ast.Program(declarations=(model, ruleset), span=span)
    assert program.declarations == (model, ruleset)  # Forward apply is retained.
    assert model.items == blocks
    assert require.expression.left.left.parts[2].text == "TDP"
    assert grouped.expression is addition


def test_empty_syntax_is_representable(span):
    assert ast.Program(span=span).declarations == ()
    assert ast.Ruleset(name=identifier("Empty", span), span=span).requirements == ()
    assert ast.ConfigurationGroup(name=identifier("Empty", span), span=span).items == ()
    assert ast.ConfigurationOption(name=identifier("Empty", span), span=span).properties == ()


@pytest.mark.parametrize("model_type", ["Desktop", "Laptop", "Server"])
def test_computer_types(model_type, span):
    assert ast.ComputerModel(model_type=model_type, name=string("D", span), span=span).items == ()


@pytest.mark.parametrize("offset,line,column", [(-1, 1, 1), (0, 0, 1), (0, 1, 0)])
def test_invalid_source_positions(offset, line, column):
    with pytest.raises(ValueError):
        SourcePosition(offset=offset, line=line, column=column)


def test_source_ranges(span):
    assert span.end.offset - span.start.offset == 10
    assert SourceSpan(source_id="empty.dsl", start=span.start, end=span.start).start == span.start
    with pytest.raises(ValueError):
        SourceSpan(source_id="bad.dsl", start=span.end, end=span.start)
    with pytest.raises(ValueError):
        SourceSpan(source_id="", start=span.start, end=span.end)
    with pytest.raises(ValueError):
        SourceSpan(source_id="bad.dsl", start=span.end,
                   end=SourcePosition(offset=20, line=1, column=1))
