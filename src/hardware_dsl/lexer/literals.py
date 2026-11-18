"""Lexical decoding only; no registry or measurement normalization."""

import json
from decimal import Decimal


class LexicalIssue(Exception):
    def __init__(self, code: str, message: str, start: int, end: int):
        self.code, self.message, self.start, self.end = code, message, start, end
        super().__init__(message)


def decode_string(token) -> str:
    raw = str(token)
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        offset = token.start_pos + exc.pos
        raise LexicalIssue("LEX_INVALID_ESCAPE" if "escape" in exc.msg.lower()
                           else "LEX_INVALID_STRING", exc.msg, offset,
                           min(offset + 1, token.end_pos)) from exc
    if any(0xD800 <= ord(c) <= 0xDFFF for c in value):
        raise LexicalIssue("LEX_INVALID_ESCAPE", "Isolated Unicode surrogate",
                           token.start_pos, token.end_pos)
    return value


def decode_number(lexeme: str) -> int | Decimal:
    # int may raise ValueError for the interpreter's digit limit. The facade
    # reports this separately; never change process-global limits here.
    return Decimal(lexeme) if "." in lexeme else int(lexeme)
