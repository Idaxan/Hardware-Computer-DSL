"""Coordinates in the unmodified input, including CRLF and Unicode."""

from bisect import bisect_right
import re

from hardware_dsl.source import SourcePosition, SourceSpan


class SourceMap:
    def __init__(self, text: str, source_id: str):
        if not isinstance(text, str):
            raise TypeError("text must be str")
        if not isinstance(source_id, str) or not source_id:
            raise ValueError("source_id must be a nonempty string")
        self.text = text
        self.source_id = source_id
        self._starts = [0] + [m.end() for m in re.finditer(r"\r\n|\r|\n", text)]

    def position(self, offset: int) -> SourcePosition:
        if not 0 <= offset <= len(self.text):
            raise ValueError("Offset outside source")
        index = bisect_right(self._starts, offset) - 1
        return SourcePosition(offset=offset, line=index + 1,
                              column=offset - self._starts[index] + 1)

    def span(self, start: int, end: int) -> SourceSpan:
        return SourceSpan(source_id=self.source_id, start=self.position(start),
                          end=self.position(end))
