"""Iterative parse-tree to frozen AST conversion; no domain validation."""

from dataclasses import replace
from typing import cast

from lark import Token, Tree

from hardware_dsl.ast import nodes as ast
from hardware_dsl.lexer.literals import LexicalIssue, decode_number, decode_string
from .diagnostics import ParserResourceError
from .locations import SourceMap


class ASTBuilder:
    def __init__(self, source: SourceMap):
        self.source = source

    def token_span(self, token: Token):
        return self.source.span(token.start_pos, token.end_pos)

    def identifier(self, token: Token) -> ast.Identifier:
        return ast.Identifier(text=str(token), span=self.token_span(token))

    def string(self, token: Token) -> ast.StringLiteral:
        return ast.StringLiteral(value=decode_string(token), lexeme=str(token),
                                 span=self.token_span(token))

    def number(self, tokens: list[Token]) -> ast.NumberLiteral:
        first, last = tokens[0], tokens[-1]
        if len(tokens) == 2 and first.end_pos != last.start_pos:
            raise LexicalIssue("LEX_INVALID_NUMBER", "A value sign must touch its number",
                               first.start_pos, last.end_pos)
        lexeme = self.source.text[first.start_pos:last.end_pos]
        try:
            value = decode_number(lexeme)
        except ValueError as exc:
            raise ParserResourceError("Numeric conversion exceeded interpreter limits") from exc
        return ast.NumberLiteral(value=value, lexeme=lexeme,
                                 span=self.source.span(first.start_pos, last.end_pos))

    def build(self, tree: Tree) -> ast.Program:
        results = {}
        for branch in tree.iter_subtrees():
            children = [results[id(c)] if isinstance(c, Tree) else c for c in branch.children]
            if branch.data == "program":
                result = ast.Program(declarations=tuple(children),
                                     span=self.source.span(0, len(self.source.text)))
            else:
                span = self.source.span(branch.meta.start_pos, branch.meta.end_pos)
                result = self._node(str(branch.data), children, span)
            results[id(branch)] = result
        return cast(ast.Program, results[id(tree)])

    def _node(self, rule, c, span):
        if rule == "model_type":
            return str(c[0])
        if rule == "computer_model":
            return ast.ComputerModel(model_type=c[0], name=self.string(c[1]),
                                     items=tuple(c[3:-1]), span=span)
        if rule == "component":
            return ast.ComponentDeclaration(category=self.identifier(c[0]), name=self.identifier(c[1]),
                                            properties=tuple(c[3:-1]), span=span)
        if rule == "property":
            return ast.Property(name=self.identifier(c[0]), value=c[2], span=span)
        if rule == "config_group":
            return ast.ConfigurationGroup(name=self.identifier(c[1]), items=tuple(c[3:-1]), span=span)
        if rule == "config_option":
            return ast.ConfigurationOption(name=self.identifier(c[0]), properties=tuple(c[2:-1]), span=span)
        if rule == "ruleset":
            return ast.Ruleset(name=self.identifier(c[1]), requirements=tuple(c[3:-1]), span=span)
        if rule == "constraints_block":
            return ast.ConstraintsBlock(items=tuple(c[2:-1]), span=span)
        if rule == "require_rule":
            return ast.RequireRule(expression=c[1], message=self.string(c[3]), span=span)
        if rule == "apply_rule":
            return ast.ApplyRule(ruleset=self.identifier(c[1]), span=span)
        if rule == "string":
            return self.string(c[0])
        if rule == "boolean":
            return ast.BooleanLiteral(value=str(c[0]) == "true", span=span)
        if rule == "null":
            return ast.NullLiteral(span=span)
        if rule == "value_number":
            return self.number(c)
        if rule in ("value_quantity", "expression_quantity"):
            number = c[0] if rule == "value_quantity" else self.number([c[0]])
            return replace(number, unit=c[1] if len(c) == 2 else None, span=span)
        if rule == "unit":
            return self.identifier(c[0])
        if rule == "array":
            return ast.ArrayValue(items=tuple(c[1:-1:2]), span=span)
        if rule == "object":
            return ast.ObjectValue(entries=tuple(c[1:-1:2]), span=span)
        if rule == "object_property":
            key = self.string(c[0]) if c[0].type == "STRING" else self.identifier(c[0])
            return ast.ObjectEntry(key=key, value=c[2], span=span)
        if rule == "reference":
            return ast.Reference(parts=tuple(self.identifier(t) for t in c[::2]), span=span)
        if rule == "comparison_operator":
            return str(c[0])
        if rule in ("comparison_expression", "additive_expression", "multiplicative_expression"):
            result = c[0]
            for index in range(1, len(c), 2):
                right = c[index + 1]
                result = ast.BinaryExpression(operator=str(c[index]), left=result, right=right,
                                             span=self.source.span(result.span.start.offset, right.span.end.offset))
            return result
        if rule == "unary_expression":
            result = c[-1]
            for sign in reversed(c[:-1]):
                result = ast.UnaryExpression(operator=str(sign), operand=result,
                                            span=self.source.span(sign.start_pos, result.span.end.offset))
            return result
        if rule == "grouped_expression":
            return ast.GroupedExpression(expression=c[1], span=span)
        raise RuntimeError(f"INTERNAL_TRANSFORM_ERROR: unhandled grammar rule {rule}")
