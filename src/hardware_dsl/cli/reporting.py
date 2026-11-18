"""Versioned CLI output, independent of domain validation."""
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from decimal import Decimal
import json

from hardware_dsl.ast.nodes import Node


def json_value(value):
    if isinstance(value, Decimal):
        return {'decimal': str(value)}
    if is_dataclass(value):
        result = {f.name: json_value(getattr(value, f.name)) for f in fields(value)}
        if isinstance(value, Node):
            result['node_type'] = type(value).__name__
        return result
    if isinstance(value, Mapping):
        return {k: json_value(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_value(v) for v in value]
    return value


def render(report: dict, format_: str) -> str:
    if format_ == 'json':
        return json.dumps(json_value(report), ensure_ascii=True, allow_nan=False)
    lines = [f"{report['command']}: {report['status']} (stage: {report['stage']})"]
    if 'mode' in report:
        lines.append(f"Mode: {report['mode']}; completion: {report.get('completion', {}).get('status', 'not_checked')}")
        lines.append('Results apply only to supplied data, completion profile and declared constraints.')
    if 'declarations' in report:
        lines.append(f"Declarations: {report['declarations']}")
    if 'instances' in report:
        lines.append(f"Instances: {len(report['instances'])}")
    if report.get('completion', {}).get('missing'):
        lines.extend(report['completion']['missing'])
    for diagnostic in report.get('diagnostics', []):
        diagnostic = json_value(diagnostic)
        span = diagnostic.get('span')
        location = f"{span['source_id']}:{span['start']['line']}:{span['start']['column']}: " if span else ''
        lines.append(f"{location}{diagnostic['code']}: {diagnostic['message']}")
    for outcome in report.get('requirements', []):
        span = outcome['span']
        location = f'{span.source_id}:{span.start.line}:{span.start.column}'
        lines.append(f"Requirement {outcome['occurrence']}: {outcome['status']} at {location}"
                     + (f" — {outcome['message']}" if outcome['message'] else ''))
    return '\n'.join(lines)
