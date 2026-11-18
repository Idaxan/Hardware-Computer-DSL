"""Ordered conjunction of requirement occurrences, with failures distinct from errors."""
from dataclasses import dataclass, replace

from hardware_dsl.ast import nodes as ast
from hardware_dsl.configuration.engine import MaterializedConfiguration
from hardware_dsl.domain.units import UnitRegistry
from hardware_dsl.source import SourceSpan
from hardware_dsl.validation.program_types import ProgramTyping
from .evaluator import ConstraintDiagnostic, _Evaluator


@dataclass(frozen=True, slots=True, kw_only=True)
class RequirementOutcome:
    occurrence: int
    requirement: ast.RequireRule
    ruleset_name: str | None
    application_span: SourceSpan | None
    status: str
    message: str | None = None
    diagnostics: tuple[ConstraintDiagnostic, ...] = ()
    rounded: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class ConstraintReport:
    configuration: MaterializedConfiguration
    outcomes: tuple[RequirementOutcome, ...]
    diagnostics: tuple[ConstraintDiagnostic, ...] = ()

    @property
    def passed(self) -> bool:
        return not self.diagnostics and self.configuration.constraints_evaluated and all(o.status == 'passed' for o in self.outcomes)

    @property
    def failures(self) -> tuple[RequirementOutcome, ...]:
        return tuple(o for o in self.outcomes if o.status == 'failed')

    @property
    def errors(self) -> tuple[ConstraintDiagnostic, ...]:
        return self.diagnostics + tuple(d for o in self.outcomes for d in o.diagnostics)


def evaluate_constraints(configuration: MaterializedConfiguration, typing: ProgramTyping, *,
                         units: UnitRegistry) -> ConstraintReport:
    diagnostics = []
    def error(code, message, node):
        diagnostics.append(ConstraintDiagnostic(code=code, message=message, span=node.span))
    if typing.has_errors or typing.resolution.has_errors:
        error('CONSTRAINT_PREREQUISITE', 'Successful name and type validation is required', configuration.source)
    if not any(node is configuration.source for node in typing.resolution.program.declarations):
        error('CONSTRAINT_PROVENANCE', 'Configuration and typing must come from the same source program', configuration.source)
    if diagnostics:
        return ConstraintReport(configuration=replace(configuration, constraints_evaluated=False), outcomes=(), diagnostics=tuple(diagnostics))
    applications = {id(binding.application): binding.ruleset for binding in typing.resolution.rulesets if binding.computer is configuration.source}
    occurrences = []
    for block in configuration.source.items:
        if isinstance(block, ast.ConstraintsBlock):
            for item in block.items:
                if isinstance(item, ast.RequireRule):
                    occurrences.append((item, None, None))
                else:
                    target = applications.get(id(item))
                    if target is None:
                        error('CONSTRAINT_RULESET_UNRESOLVED', f'No resolved ruleset {item.ruleset.text!r}', item)
                    else:
                        occurrences.extend((r, target.name.text, item.span) for r in target.requirements)
    if len(occurrences) != len(configuration.requirements) or any(
        origin[0] is not rule for origin, rule in zip(occurrences, configuration.requirements)):
        error('CONSTRAINT_PROVENANCE', 'Materialized requirements differ from the resolved source', configuration.source)
    if diagnostics:
        return ConstraintReport(configuration=replace(configuration, constraints_evaluated=False), outcomes=(), diagnostics=tuple(diagnostics))
    for declaration in typing.resolution.program.declarations:
        if isinstance(declaration, ast.Ruleset) and not declaration.requirements:
            error('CONSTRAINT_EMPTY_RULESET', f'Ruleset {declaration.name.text!r} is empty', declaration)
    evaluator = _Evaluator(configuration.instances, units)
    outcomes = []
    for index, (rule, ruleset, application_span) in enumerate(occurrences, 1):
        result = evaluator.evaluate(rule.expression, require_boolean=True)
        status = 'error' if result.has_errors else 'passed' if result.value is True else 'failed'
        outcomes.append(RequirementOutcome(occurrence=index, requirement=rule, ruleset_name=ruleset,
            application_span=application_span, status=status,
            message=rule.message.value if status == 'failed' else None,
            diagnostics=result.diagnostics, rounded=result.rounded))
    return ConstraintReport(configuration=replace(configuration, constraints_evaluated=True),
                            outcomes=tuple(outcomes), diagnostics=tuple(diagnostics))
