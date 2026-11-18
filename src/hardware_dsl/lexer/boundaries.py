"""Significant-token refinement; no category or unit registry lookup."""

from lark import Token, UnexpectedCharacters

from .literals import LexicalIssue, decode_string
from .tokens import KEYWORDS


class PropertyBoundaryPostLex:
    # Keep scanner-only terminals available even though no grammar accepts them.
    always_accept = ("IDENTIFIER", "UNTERMINATED_COMMENT", "UNTERMINATED_STRING")

    def process(self, stream):
        def checked():
            for token in stream:
                if token.type == "UNTERMINATED_COMMENT":
                    raise LexicalIssue("LEX_UNTERMINATED_COMMENT", "Unterminated block comment",
                                       token.start_pos, token.end_pos)
                if token.type == "UNTERMINATED_STRING":
                    raise LexicalIssue("LEX_UNTERMINATED_STRING", "Unterminated string",
                                       token.start_pos, token.end_pos)
                if token.type == "STRING":
                    decode_string(token)
                if token.type == "IDENTIFIER" and str(token) in KEYWORDS:
                    token = Token.new_borrow_pos(KEYWORDS[str(token)], str(token), token)
                yield token

        iterator = iter(checked())
        current = next(iterator, None)
        previous = None
        while current is not None:
            try:
                following = next(iterator, None)
            except (LexicalIssue, UnexpectedCharacters):
                # Let the parser reject the earlier current token before
                # reporting a lexical error encountered by our lookahead.
                yield current
                raise
            if following is not None:
                adjacent = current.end_pos == following.start_pos
                if (previous is not None and previous.type in ("COLON", "COMMA", "LBRACKET")
                    and current.type in ("PLUS", "MINUS")
                    and following.type == "UNSIGNED_NUMBER" and not adjacent):
                    raise LexicalIssue("LEX_INVALID_NUMBER", "A value sign must touch its number",
                                       current.start_pos, following.end_pos)
                if adjacent and (
                    current.type == "UNSIGNED_NUMBER" and
                    (following.type in ("IDENTIFIER", "DOT", "UNSIGNED_NUMBER")
                     or following.type in KEYWORDS.values())
                    or current.type == "DOT" and following.type == "UNSIGNED_NUMBER"
                ):
                    raise LexicalIssue("LEX_INVALID_NUMBER", "Invalid number or missing unit separator",
                                       current.start_pos, following.end_pos)
                if current.type == "IDENTIFIER" and following.type == "COLON":
                    current = Token.new_borrow_pos("PROPERTY_NAME", str(current), current)
            yield current
            previous = current
            current = following
