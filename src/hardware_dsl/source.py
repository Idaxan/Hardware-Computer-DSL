"""Source locations shared by syntax nodes and future diagnostics."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class SourcePosition:
    """Zero-based Unicode character offset and one-based line/column."""

    offset: int
    line: int
    column: int

    def __post_init__(self) -> None:
        if self.offset < 0 or self.line < 1 or self.column < 1:
            raise ValueError("Invalid source position")


@dataclass(frozen=True, slots=True, kw_only=True)
class SourceSpan:
    """Half-open [start, end) range in a named source, not a byte range.

    Empty ranges are allowed for empty productions. The source provider is
    responsible for ensuring offsets and line/column values match its text.
    """

    source_id: str
    start: SourcePosition
    end: SourcePosition

    def __post_init__(self) -> None:
        if not self.source_id:
            raise ValueError("A source identifier is required")
        if self.end.offset < self.start.offset:
            raise ValueError("Source span ends before it starts")
        if (self.end.line, self.end.column) < (self.start.line, self.start.column):
            raise ValueError("Source span coordinates are reversed")
