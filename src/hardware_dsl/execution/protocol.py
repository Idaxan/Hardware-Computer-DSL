"""Bounded flat AST transport. No pickle, imports from payloads, or recursive trees."""
import json
import math
import types
import typing
from dataclasses import fields
from decimal import Decimal, InvalidOperation

from hardware_dsl.ast import nodes
from hardware_dsl.parser.locations import SourceMap
from .diagnostics import ExecutionError, ResourceLimitError
from .policy import DEFAULT_POLICY

CLASSES = {name: cls for name, cls in vars(nodes).items()
           if isinstance(cls, type) and issubclass(cls, nodes.Node)
           and cls not in (nodes.Node, nodes.Literal)}
HINTS = {name: typing.get_type_hints(cls) for name, cls in CLASSES.items()}


def decode_result(data):
    """Validate the outer outcome before reconstructing any public exception."""
    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError('Duplicate JSON field')
            value[key] = item
        return value
    try:
        value = json.loads(data, object_pairs_hook=unique)
        if not isinstance(value, dict) or type(value.get('version')) is not int or value['version'] != 1:
            raise ValueError('Result version')
        kind = value['kind']
        schemas = {
            'ok': {'ast', 'parse_seconds'},
            'syntax': {'code', 'message', 'span', 'unexpected', 'expected'},
            'resource': {'code', 'limit', 'observed', 'span'},
            'ambiguity': {'span', 'alternatives'},
            'interpreter_resource': {'message'},
            'allocation_failure': {'message'},
        }
        required = schemas[kind] | {'kind', 'version'}
        metrics = {'worker_pid', 'worker_seconds', 'peak_working_set_bytes'}
        if not required <= value.keys() or value.keys() - required - metrics:
            raise ValueError('Outcome fields')
        for key in ('parse_seconds', 'worker_seconds', 'limit', 'observed'):
            if key in value and value[key] is not None:
                if type(value[key]) not in (int, float) or not math.isfinite(value[key]) or value[key] < 0:
                    raise ValueError('Numeric outcome field')
        for key in ('worker_pid', 'peak_working_set_bytes'):
            if key in value and (type(value[key]) is not int or value[key] < 0):
                raise ValueError('Integer metric')
        if kind == 'ok' and not metrics <= value.keys():
            raise ValueError('Missing worker metrics')
        for key in ('code', 'message', 'unexpected'):
            if key in value and value[key] is not None and type(value[key]) is not str:
                raise ValueError('Text outcome field')
        for key in ('code', 'message'):
            if key in value and value[key] is None:
                raise ValueError('Null outcome field')
        for key in ('expected', 'alternatives'):
            if key in value and (not isinstance(value[key], list) or any(type(x) is not str for x in value[key])):
                raise ValueError('Outcome strings')
        if 'span' in value:
            span = value['span']
            if span is None:
                if kind != 'resource':
                    raise ValueError('Missing span')
            elif not isinstance(span, list) or len(span) != 2 or any(type(x) is not int for x in span):
                raise ValueError('Outcome span')
        return value
    except (ValueError, TypeError, KeyError, RecursionError) as exc:
        raise ExecutionError('EXECUTION_PROTOCOL_ERROR', str(exc)) from exc


def encode_json(value, source_id, policy=DEFAULT_POLICY):
    output = bytearray()
    for chunk in json.JSONEncoder(ensure_ascii=True, separators=(',', ':'), allow_nan=False).iterencode(value):
        data = chunk.encode('ascii')
        if len(output) + len(data) > policy.result_bytes:
            raise ResourceLimitError('RESOURCE_RESULT_LIMIT', source_id=source_id,
                                     limit=policy.result_bytes, observed=len(output)+len(data))
        output.extend(data)
    return bytes(output)


def encode_ast(root):
    records, indices = [], {}
    todo = [(root, False)]
    while todo:
        node, visited = todo.pop()
        if id(node) in indices:
            continue
        if not visited:
            todo.append((node, True))
            for field in fields(node):
                value = getattr(node, field.name)
                if isinstance(value, nodes.Node):
                    todo.append((value, False))
                elif isinstance(value, tuple):
                    todo.extend((v, False) for v in reversed(value))
            continue
        def scalar(value):
            if isinstance(value, nodes.Node):
                return {'ref': indices[id(value)]}
            if isinstance(value, tuple):
                return [scalar(v) for v in value]
            if isinstance(value, Decimal):
                return {'decimal': str(value)}
            if type(value) is int:
                return {'integer': str(value)}
            return value
        record = {field.name: scalar(getattr(node, field.name))
                  for field in fields(node) if field.name != 'span'}
        record['tag'] = type(node).__name__
        record['span'] = [node.span.start.offset, node.span.end.offset]
        indices[id(node)] = len(records)
        records.append(record)
    return {'nodes': records, 'root': indices[id(root)]}


def _matches(value, hint):
    origin, args = typing.get_origin(hint), typing.get_args(hint)
    if origin in (typing.Union, types.UnionType):
        return any(_matches(value, arg) for arg in args)
    if origin is typing.Literal:
        return value in args and type(value) is str
    if origin is tuple:
        return isinstance(value, tuple) and all(_matches(v, args[0]) for v in value)
    if hint in (str, bool, int, type(None)):
        return type(value) is hint
    return isinstance(value, hint)


def decode_ast(payload, text, source_id, policy=DEFAULT_POLICY):
    """Require postorder references, exact field schemas and fully reachable records."""
    try:
        if set(payload) != {'nodes', 'root'}:
            raise ValueError('AST envelope')
        records, root = payload['nodes'], payload['root']
        if not isinstance(records, list) or not 1 <= len(records) <= 4 * policy.tokens + 1:
            raise ValueError('node budget')
        if type(root) is not int or root != len(records)-1:
            raise ValueError('root index')
        source, built, edges = SourceMap(text, source_id), [], []
        for record in records:
            cls = CLASSES[record['tag']]
            if set(record) != {'tag'} | {f.name for f in fields(cls)}:
                raise ValueError('fields')
            span = record['span']
            if not isinstance(span, list) or len(span) != 2 or any(type(x) is not int for x in span):
                raise ValueError('span')
            children = []
            def scalar(value):
                if isinstance(value, dict):
                    if set(value) == {'ref'}:
                        index = value['ref']
                        if type(index) is not int or not 0 <= index < len(built):
                            raise ValueError('cyclic/forward reference')
                        children.append(index)
                        return built[index]
                    if set(value) == {'integer'}:
                        raw = value['integer']
                        if type(raw) is not str or len(raw) > policy.number_digits + 1:
                            raise ValueError('integer')
                        return int(raw)
                    if set(value) == {'decimal'}:
                        raw = value['decimal']
                        if type(raw) is not str or len(raw) > policy.number_digits + 16:
                            raise ValueError('decimal')
                        result = Decimal(raw)
                        if not result.is_finite():
                            raise ValueError('nonfinite')
                        return result
                    raise ValueError('tagged value')
                if isinstance(value, list):
                    if len(value) > max(policy.items, policy.path_segments):
                        raise ValueError('collection')
                    if any(not isinstance(v, dict) or set(v) != {'ref'} for v in value):
                        raise ValueError('child list')
                    return tuple(scalar(v) for v in value)
                if value is None or type(value) in (str, bool):
                    return value
                raise ValueError('scalar')
            kwargs = {f.name: scalar(record[f.name]) for f in fields(cls) if f.name != 'span'}
            if not all(_matches(v, HINTS[record['tag']][k]) for k, v in kwargs.items()):
                raise ValueError('field type')
            kwargs['span'] = source.span(*span)
            built.append(cls(**kwargs))
            edges.append(children)
        reachable, todo = set(), [root]
        while todo:
            index = todo.pop()
            if index not in reachable:
                reachable.add(index)
                todo.extend(edges[index])
        if len(reachable) != len(records) or not isinstance(built[root], nodes.Program):
            raise ValueError('unreachable records or nonprogram root')
        return built[root]
    except (KeyError, TypeError, ValueError, IndexError, InvalidOperation) as exc:
        raise ExecutionError('EXECUTION_PROTOCOL_ERROR', str(exc)) from exc
