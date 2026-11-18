"""Cheap lexical budgets before regex/Earley; AST postchecks are independent."""
from dataclasses import fields

from hardware_dsl.ast.nodes import Node
from hardware_dsl.parser.locations import SourceMap
from hardware_dsl.parser.diagnostics import DSLParseError, SyntaxDiagnostic
from .diagnostics import ResourceLimitError
from .policy import DEFAULT_POLICY


def bounded_utf8(text, source_id, policy=DEFAULT_POLICY):
    """Bound copying, including malformed Unicode (transported with surrogatepass).

    The lexer remains responsible for malformed Unicode in its lexical context.
    A surrogate consumes three transport bytes but is not a valid UTF-8 spelling.
    """
    output = bytearray()
    surrogate = None
    for offset, char in enumerate(text):
        if 0xD800 <= ord(char) <= 0xDFFF and surrogate is None:
            surrogate = offset
        data = char.encode('utf-8', errors='surrogatepass')
        if len(output) + len(data) > policy.source_bytes:
            if surrogate is not None:
                # The transport encoding is not a valid UTF-8 size measurement.
                # Do not misreport an encountered encoding failure as byte excess.
                source = SourceMap(text[:offset+1], source_id)
                raise DSLParseError(SyntaxDiagnostic(code='LEX_INVALID_CHARACTER',
                    message='Isolated Unicode surrogate in source',
                    span=source.span(surrogate, surrogate+1), unexpected=text[surrogate]))
            raise ResourceLimitError('RESOURCE_SOURCE_LIMIT', source_id=source_id,
                                     limit=policy.source_bytes, observed=len(output) + len(data))
        output.extend(data)
    return bytes(output)


def raw_limits(text, source_id, policy=DEFAULT_POLICY):
    """Scan one character at a time; never run an unbounded token regex."""
    source = SourceMap(text, source_id)

    def check(kind, count, limit, start, end):
        if count > limit:
            raise ResourceLimitError('RESOURCE_' + kind + '_LIMIT', source_id=source_id,
                                     limit=limit, observed=count, span=source.span(start, end))

    i = 0
    while i < len(text):
        start = i
        char = text[i]
        comment = text.startswith('//', i) or text.startswith('/*', i)
        if char == '"' or comment:
            block = text.startswith('/*', i)
            string = char == '"'
            i += 1 if string else 2
            size = i - start
            escaped = False
            while i < len(text):
                if not string and not block and text[i] in '\r\n':
                    break
                c = text[i]
                size += len(c.encode('utf-8', errors='surrogatepass'))
                i += 1
                check('STRING' if string else 'COMMENT', size,
                      policy.string_bytes if string else policy.comment_bytes, start, i)
                if string:
                    if c == '"' and not escaped:
                        break
                    escaped = c == '\\' and not escaped
                elif block and c == '*' and i < len(text) and text[i] == '/':
                    i += 1
                    size += 1
                    check('COMMENT', size, policy.comment_bytes, start, i)
                    break
        elif char.isascii() and (char.isalpha() or char == '_'):
            while i < len(text) and text[i].isascii() and (text[i].isalnum() or text[i] == '_'):
                i += 1
                check('IDENTIFIER', i-start, policy.identifier_chars, start, i)
        elif char in '0123456789':
            digits = 0
            dot = False
            while i < len(text):
                if text[i] in '0123456789':
                    digits += 1
                elif text[i] == '.' and not dot and i+1 < len(text) and text[i+1] in '0123456789':
                    dot = True
                else:
                    break
                i += 1
                check('NUMBER', digits, policy.number_digits, start, i)
        else:
            i += 1


def token_limits(tokens, source_id, policy=DEFAULT_POLICY):
    """Consume the existing lexer's tokens; uncertain malformed structure is deferred."""
    stack = []
    prefix = 0
    path = 0
    previous = None
    operand = True
    for count, token in enumerate(tokens, 1):
        def check(kind, observed, limit):
            if observed > limit:
                raise ResourceLimitError('RESOURCE_' + kind + '_LIMIT', source_id=source_id,
                                         limit=limit, observed=observed)
        check('TOKEN', count, policy.tokens)
        value = str(token)
        kind = token.type
        if value in ('{', '[', '('):
            stack.append(value)
            check('DEPTH', len(stack), policy.depth)
        elif value in ('}', ']', ')'):
            if stack and stack[-1] == {'}':'{', ']':'[', ')':'('}[value]:
                stack.pop()
        if kind in ('PLUS', 'MINUS') and operand:
            prefix += 1
            check('UNARY', prefix, policy.unary)
        else:
            prefix = 0
            operand = kind in ('REQUIRE', 'LPAR', 'STAR', 'SLASH', 'PLUS', 'MINUS',
                               'EQ', 'NE', 'LT', 'LE', 'GT', 'GE', 'CONTAINS', 'IN')
        if kind == 'IDENTIFIER':
            path = path + 1 if previous == 'DOT' else 1
            check('PATH', path, policy.path_segments)
        elif kind != 'DOT':
            path = 0
        previous = kind
        yield token


def structural_limits(tokens, source_id, policy=DEFAULT_POLICY):
    """Count definite child starts per grammar frame, before constructing Earley states.

    Only lexically complete input reaches this pass. Unknown frames do not guess.
    A completed AST is always checked again.
    """
    frames = [['program', 0, True]]
    for i, t in enumerate(tokens):
        kind = t.type
        current = frames[-1]
        mode = current[0]
        prev = tokens[i-1].type if i else None
        following = tokens[i+1].type if i+1 < len(tokens) else None
        start = False
        if mode == 'program':
            start = kind in ('DESKTOP', 'LAPTOP', 'SERVER', 'RULESET')
        elif mode == 'model':
            start = kind in ('CONFIG', 'CONSTRAINTS') or (kind == 'IDENTIFIER' and following == 'IDENTIFIER')
        elif mode in ('properties', 'config'):
            start = kind == 'PROPERTY_NAME' or (mode == 'config' and kind == 'IDENTIFIER' and following == 'LBRACE')
        elif mode in ('rules', 'constraints'):
            start = kind == 'REQUIRE' or (mode == 'constraints' and kind == 'APPLY')
        elif mode in ('array', 'object'):
            if kind == 'COMMA':
                current[2] = True
            elif current[2] and kind not in ('RBRACKET', 'RBRACE'):
                start = True
                current[2] = False
        if start:
            current[1] += 1
            if current[1] > policy.items:
                raise ResourceLimitError('RESOURCE_ITEM_LIMIT', source_id=source_id,
                                         limit=policy.items, observed=current[1])
        if kind in ('LBRACE', 'LBRACKET', 'LPAR'):
            new = 'unknown'
            if kind == 'LBRACKET':
                new = 'array'
            elif kind == 'LBRACE':
                if mode == 'program' and i >= 2:
                    new = 'rules' if tokens[i-2].type == 'RULESET' else 'model'
                elif mode == 'model':
                    new = 'constraints' if prev == 'CONSTRAINTS' else (
                        'config' if i >= 2 and tokens[i-2].type == 'CONFIG' else 'properties')
                elif mode == 'config' and prev == 'IDENTIFIER':
                    new = 'properties'
                elif prev in ('COLON', 'LBRACKET', 'COMMA'):
                    new = 'object'
            frames.append([new, 0, True])
        elif kind in ('RBRACE', 'RBRACKET', 'RPAR') and len(frames) > 1:
            frames.pop()


def ast_limits(root, source_id, policy=DEFAULT_POLICY):
    todo = [root]
    while todo:
        node = todo.pop()
        for field in fields(node):
            value = getattr(node, field.name)
            if isinstance(value, tuple):
                limit = policy.path_segments if field.name == 'parts' else policy.items
                if len(value) > limit:
                    raise ResourceLimitError('RESOURCE_PATH_LIMIT' if field.name == 'parts' else 'RESOURCE_ITEM_LIMIT',
                                             source_id=source_id, limit=limit, observed=len(value), span=node.span)
                todo.extend(v for v in value if isinstance(v, Node))
            elif isinstance(value, Node):
                todo.append(value)
