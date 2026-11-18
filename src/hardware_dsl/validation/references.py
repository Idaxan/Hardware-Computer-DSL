"""Resolve names only against an explicitly supplied active configuration view."""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from hardware_dsl.ast import nodes as ast
from hardware_dsl.domain.catalog import freeze_value
from .resolution import ResolutionDiagnostic, ResolutionError


def _freeze(value):
    if isinstance(value, ast.Node):
        return value
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return freeze_value(value)


@dataclass(frozen=True, slots=True, kw_only=True)
class ActiveInstanceView:
    """Caller-provided name/category/property view, not an instance materializer."""
    name: str
    category: str
    properties: Mapping[str, object]

    def __post_init__(self):
        object.__setattr__(self, 'properties', _freeze(self.properties))


@dataclass(frozen=True, slots=True, kw_only=True)
class ResolvedReference:
    reference: ast.Reference
    instance: ActiveInstanceView
    value: object


def resolve_reference(reference: ast.Reference, instances: Sequence[ActiveInstanceView]) -> ResolvedReference:
    """No selections or category cardinality inferred from unselected option declarations."""
    def fail(code, message, span=None):
        raise ResolutionError(ResolutionDiagnostic(code=code, message=message, span=span or reference.span))
    if len(reference.parts) < 2:
        fail('RES_REFERENCE_SHAPE', 'A qualified reference requires at least two segments')
    seen = set()
    for instance in instances:
        if instance.name in seen:
            fail('RES_DUPLICATE_ACTIVE_INSTANCE', f'Duplicate active instance {instance.name!r}')
        seen.add(instance.name)
    root = reference.parts[0]
    candidates = [i for i in instances if i.name == root.text or i.category == root.text]
    if not candidates:
        fail('RES_UNKNOWN_INSTANCE', f'No active instance or category alias {root.text!r}', root.span)
    if len(candidates) != 1:
        fail('RES_AMBIGUOUS_INSTANCE', f'{root.text!r} identifies multiple active instances: '+
             ', '.join(i.name for i in candidates), root.span)
    instance = candidates[0]
    value = instance.properties
    for segment in reference.parts[1:]:
        if isinstance(value, ast.ObjectValue):
            matches = [entry for entry in value.entries if (
                entry.key.text if isinstance(entry.key, ast.Identifier) else entry.key.value) == segment.text]
            if len(matches) > 1:
                fail('RES_AMBIGUOUS_PROPERTY', f'Duplicate property {segment.text!r}', segment.span)
            if not matches:
                fail('RES_UNKNOWN_PROPERTY', f'Unknown property {segment.text!r}', segment.span)
            value = matches[0].value
        elif isinstance(value, Mapping):
            if segment.text not in value:
                fail('RES_UNKNOWN_PROPERTY', f'Unknown property {segment.text!r}', segment.span)
            value = value[segment.text]
        else:
            fail('RES_PROPERTY_PATH', f'Cannot traverse property {segment.text!r} through a non-object', segment.span)
    return ResolvedReference(reference=reference, instance=instance, value=value)
