"""Source-to-AST parser API and structured diagnostics."""

from .api import HardwareDSLParser, parse_program
from .diagnostics import DSLParseError, ParserAmbiguityError, ParserResourceError, SyntaxDiagnostic

__all__ = ["parse_program", "HardwareDSLParser", "DSLParseError", "SyntaxDiagnostic",
           "ParserAmbiguityError", "ParserResourceError"]
