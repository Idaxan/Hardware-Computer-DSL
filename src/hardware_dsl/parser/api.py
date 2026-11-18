"""Production syntax facade. No file I/O, catalog lookup or semantic execution."""

from functools import lru_cache
from importlib.resources import files

from lark import Lark, UnexpectedCharacters, UnexpectedEOF, UnexpectedToken

from hardware_dsl.ast.nodes import Program
from hardware_dsl.lexer.boundaries import PropertyBoundaryPostLex
from hardware_dsl.lexer.literals import LexicalIssue
from hardware_dsl.lexer.tokens import token_label
from .diagnostics import DSLParseError, ParserAmbiguityError, ParserResourceError, SyntaxDiagnostic
from .locations import SourceMap
from .transformer import ASTBuilder


class HardwareDSLParser:
    def __init__(self):
        grammar = files("hardware_dsl.parser").joinpath("phase3.lark").read_text(encoding="utf-8")
        self._parser = Lark(grammar, start="program", parser="earley", lexer="basic",
                            postlex=PropertyBoundaryPostLex(), ambiguity="explicit",
                            propagate_positions=True, maybe_placeholders=False)

    def parse_program(self, text: str, *, source_id: str) -> Program:
        source = SourceMap(text, source_id)
        try:
            tree = self._parser.parse(text)
            for branch in tree.iter_subtrees():
                if branch.data == "_ambig":
                    raise ParserAmbiguityError(source.span(0, len(text)),
                                               tuple(child.pretty() for child in branch.children))
            return ASTBuilder(source).build(tree)
        except LexicalIssue as exc:
            raise DSLParseError(SyntaxDiagnostic(code=exc.code, message=exc.message,
                                span=source.span(exc.start, exc.end),
                                unexpected=text[exc.start:exc.end])) from exc
        except UnexpectedCharacters as exc:
            raise DSLParseError(SyntaxDiagnostic(code="LEX_INVALID_CHARACTER",
                message="Unexpected character", span=source.span(exc.pos_in_stream, exc.pos_in_stream + 1),
                unexpected=text[exc.pos_in_stream:exc.pos_in_stream + 1])) from exc
        except (UnexpectedToken, UnexpectedEOF) as exc:
            eof = isinstance(exc, UnexpectedEOF) or exc.token.type == "$END"
            start = len(text) if eof else exc.token.start_pos
            end = len(text) if eof else exc.token.end_pos
            expected = tuple(sorted({token_label(t) for t in exc.expected}))
            raise DSLParseError(SyntaxDiagnostic(
                code="SYN_UNEXPECTED_EOF" if eof else "SYN_UNEXPECTED_TOKEN",
                message="Unexpected end of input" if eof else "Unexpected token",
                span=source.span(start, end), unexpected=None if eof else str(exc.token),
                expected=expected)) from exc
        except RecursionError as exc:
            raise ParserResourceError("Parser exceeded interpreter nesting limits") from exc


@lru_cache(maxsize=1)
def _default_parser() -> HardwareDSLParser:
    return HardwareDSLParser()


def parse_program(text: str, *, source_id: str) -> Program:
    """Parse original source into the frozen AST, or raise DSLParseError.

    Internal ambiguities and interpreter limits raise separate RuntimeError
    subclasses. No partial AST or semantic validation is performed.
    """
    return _default_parser().parse_program(text, source_id=source_id)
