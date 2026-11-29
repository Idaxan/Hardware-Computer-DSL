"""Compose public semantic APIs without redefining hardware rules."""
from dataclasses import fields
from hardware_dsl.ast import nodes as ast
from hardware_dsl.configuration.references import active_views
from hardware_dsl.validation.references import resolve_reference
from hardware_dsl.validation.resolution import ResolutionError
from hardware_dsl.validation.resolution import resolve_program
from hardware_dsl.validation.program_types import validate_program_types
from hardware_dsl.configuration.engine import materialize_configuration
from hardware_dsl.constraints.engine import evaluate_constraints


def requirement_hardware(expression, instances):
    """Presentation metadata only: resolved references, never inferred fault."""
    views = active_views(instances)
    by_name = {i.name: i for i in instances}
    found = {}
    pending = [expression]
    while pending:
        node = pending.pop()
        if isinstance(node, ast.Reference):
            try:
                name = resolve_reference(node, views).instance.name
            except ResolutionError:
                continue
            instance = by_name[name]
            found[name] = dict(name=name, category=instance.category,
                               catalogModelId=instance.catalog_model_id, span=instance.source.span)
        elif isinstance(node, ast.Node):
            for field in fields(node):
                value = getattr(node, field.name)
                if isinstance(value, ast.Node):
                    pending.append(value)
                elif isinstance(value, tuple):
                    pending.extend(item for item in value if isinstance(item, ast.Node))
    return [found[name] for name in sorted(found)]


def validate(program, payload, registry):
    catalog, schemas, units, profile, revision = registry.load(
        payload.catalog_id, payload.type_profile_id, payload.completion_profile_id)
    report = dict(status='failed', mode=payload.mode, computer=payload.computer,
                  catalogId=payload.catalog_id, catalogRevision=revision,
                  typeProfileId=payload.type_profile_id, completionProfileId=payload.completion_profile_id,
                  completion=None, constraintsEvaluated=False, diagnostics=[])
    resolved = resolve_program(program, catalog)
    report['stage'] = 'resolution'
    if resolved.has_errors:
        report['diagnostics'] = resolved.diagnostics
        return report
    typed = validate_program_types(resolved, schemas, units)
    report['stage'] = 'typing'
    if typed.has_errors:
        report['diagnostics'] = typed.diagnostics
        return report
    built = materialize_configuration(typed, payload.computer, payload.selections,
                                      units=units, mode=payload.mode, profile=profile)
    report['stage'] = 'configuration'
    if built.has_errors:
        report['diagnostics'] = built.diagnostics
        return report
    config = built.configuration
    report.update(completion=config.completion,
                  instances=[dict(name=i.name, category=i.category, catalogModelId=i.catalog_model_id) for i in config.instances],
                  selected=[dict(group=s.group, option=s.option) for s in config.selected], stage='constraints')
    result = evaluate_constraints(config, typed, units=units)
    report.update(status='passed' if result.passed else 'failed', diagnostics=result.errors,
                  constraintsEvaluated=result.configuration.constraints_evaluated,
                  requirements=[dict(occurrence=o.occurrence, status=o.status, message=o.message,
                                     ruleset=o.ruleset_name, span=o.requirement.span,
                                     applicationSpan=o.application_span, rounded=o.rounded,
                                     hardware=requirement_hardware(o.requirement.expression, config.instances))
                                for o in result.outcomes])
    return report
