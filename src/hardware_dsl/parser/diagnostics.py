"""Public failures distinguish input errors from parser implementation failures."""

from dataclasses import dataclass

from hardware_dsl.source import SourceSpan


@dataclass(frozen=True, slots=True, kw_only=True)
class SyntaxDiagnostic:
    code: str
    message: str
    span: SourceSpan
    unexpected: str | None = None
    expected: tuple[str, ...] = ()


class DSLParseError(Exception):
    def __init__(self, diagnostic: SyntaxDiagnostic):
        self.diagnostic = diagnostic
        p = diagnostic.span.start
        super().__init__(f"{diagnostic.span.source_id}:{p.line}:{p.column}: "
                         f"{diagnostic.code}: {diagnostic.message}")


class ParserAmbiguityError(RuntimeError):
    """Unresolved derivations are a toolchain issue, not invalid hardware."""

    def __init__(self, span: SourceSpan, alternatives: tuple[str, ...]):
        self.span = span
        self.alternatives = alternatives
        super().__init__(f"PARSER_AMBIGUITY: {len(alternatives)} derivations")


class ParserResourceError(RuntimeError):
    """Interpreter/resource limits are not DSL grammar restrictions."""
