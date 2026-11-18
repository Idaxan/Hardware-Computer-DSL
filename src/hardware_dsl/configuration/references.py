"""Adapters for actual materialized names and existing reference/type APIs."""
from collections.abc import Mapping, Sequence

from hardware_dsl.ast.nodes import Reference
from hardware_dsl.domain.instances import ComponentInstance
from hardware_dsl.domain.types import TypeSpec, PropertySpec
from hardware_dsl.validation.references import ActiveInstanceView, resolve_reference
from hardware_dsl.validation.resolution import ResolutionDiagnostic, ResolutionError


def active_views(instances: Sequence[ComponentInstance]) -> tuple[ActiveInstanceView, ...]:
    views = []
    for instance in instances:
        intrinsic = {name: value.original for name, value in instance.properties.items()}
        view = dict(intrinsic)
        # An actual intrinsic field always wins over the convenience wrapper.
        view.setdefault('Specifications', intrinsic)
        views.append(ActiveInstanceView(name=instance.name, category=instance.category, properties=view))
    return tuple(views)


def reference_type_lookup(instances: Sequence[ComponentInstance]):
    views = active_views(instances)
    by_name = {instance.name: instance for instance in instances}
    def lookup(reference: Reference) -> TypeSpec:
        resolved = resolve_reference(reference, views)
        properties = by_name[resolved.instance.name].properties
        parts = [p.text for p in reference.parts[1:]]
        if parts[0] == 'Specifications' and 'Specifications' not in properties:
            parts = parts[1:]
            if not parts:
                return TypeSpec(kind='object', properties={k: PropertySpec(type=v.type) for k, v in properties.items()})
        value = None
        for part in parts:
            if not isinstance(properties, Mapping) or part not in properties:
                raise ResolutionError(ResolutionDiagnostic(code='RES_PROPERTY_PATH',
                    message=f'Cannot traverse typed property {part!r}', span=reference.span))
            value = properties[part]
            properties = value.value if value.type.kind == 'object' else None
        return value.type
    return lookup
