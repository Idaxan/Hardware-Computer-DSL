"""Select and materialize immutable instances; never execute DSL constraints."""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
import re

from hardware_dsl.ast import nodes as ast
from hardware_dsl.domain.instances import ComponentInstance
from hardware_dsl.domain.units import UnitRegistry
from hardware_dsl.lexer.tokens import KEYWORDS
from hardware_dsl.source import SourceSpan
from hardware_dsl.validation.program_types import ProgramTyping
from hardware_dsl.validation.expression_types import check_expression
from .completion import CompletionProfile, CompletionReport, check_completion
from .references import reference_type_lookup


@dataclass(frozen=True, slots=True, kw_only=True)
class ConfigurationDiagnostic:
    code: str
    message: str
    span: SourceSpan | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class SelectedOption:
    group: str
    option: str
    source: ast.ConfigurationOption
    price_delta: Decimal | None


@dataclass(frozen=True, slots=True, kw_only=True)
class MaterializedConfiguration:
    source: ast.ComputerModel
    instances: tuple[ComponentInstance, ...]
    selected: tuple[SelectedOption, ...]
    requirements: tuple[ast.RequireRule, ...]
    completion: CompletionReport
    mode: str
    constraints_evaluated: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class ConfigurationResult:
    configuration: MaterializedConfiguration | None
    diagnostics: tuple[ConfigurationDiagnostic, ...]

    @property
    def has_errors(self) -> bool:
        return bool(self.diagnostics)


@dataclass(frozen=True, slots=True)
class _Plan:
    node: ast.Node
    category: str
    catalog_id: str | None
    properties: Mapping
    quantity: int
    base: str
    series: bool


def _properties(node):
    if isinstance(node, ast.ObjectValue):
        return {p.key.text if isinstance(p.key, ast.Identifier) else p.key.value: p.value for p in node.entries}
    return {p.name.text: p.value for p in node.properties}


def materialize_configuration(typing: ProgramTyping, computer_name: str,
                              selections: Mapping[str, Sequence[str]], *, units: UnitRegistry, mode: str = 'draft',
                              profile: CompletionProfile | None = None, max_instances: int = 10000) -> ConfigurationResult:
    if mode not in ('draft', 'complete') or type(max_instances) is not int or max_instances < 1:
        raise ValueError('Use draft/complete mode and a positive integer instance budget')
    errors = []
    def error(code, message, node=None):
        errors.append(ConfigurationDiagnostic(code=code, message=message, span=getattr(node, 'span', None)))
    def failed():
        return ConfigurationResult(configuration=None, diagnostics=tuple(errors))
    if typing.has_errors or typing.resolution.has_errors:
        error('CONFIG_TYPING_REQUIRED', 'Resolve name and type errors before materialization')
        return failed()
    models = [d for d in typing.resolution.program.declarations if isinstance(d, ast.ComputerModel) and d.name.value == computer_name]
    if len(models) != 1:
        error('CONFIG_UNKNOWN_COMPUTER', f'Cannot uniquely select computer {computer_name!r}')
        return failed()
    computer = models[0]
    if not isinstance(selections, Mapping):
        error('CONFIG_SELECTION_SHAPE', 'Selections must map group names to option-name sequences', computer)
        return failed()
    groups = {i.name.text: i for i in computer.items if isinstance(i, ast.ConfigurationGroup)}
    chosen = {}
    for name, values in selections.items():
        if name not in groups:
            error('CONFIG_UNKNOWN_GROUP', f'Unknown configuration group {name!r}', computer)
            continue
        if isinstance(values, (str, bytes)) or not isinstance(values, Sequence) or any(not isinstance(v, str) for v in values):
            error('CONFIG_SELECTION_SHAPE', f'{name!r} requires a sequence of option names', groups[name])
            continue
        if len(values) != len(set(values)):
            error('CONFIG_DUPLICATE_SELECTION', f'Duplicate selected option in {name!r}', groups[name])
        chosen[name] = set(values)
    blocks = {(id(b.source), b.role): b.result for b in typing.blocks}
    catalogs = {id(b.declaration): b.model for b in typing.resolution.catalogs}

    def integer(props, key, default, node, minimum):
        value = props.get(key)
        if value is None:
            return default
        if not isinstance(value, ast.NumberLiteral) or type(value.value) is not int or value.unit is not None or value.value < minimum:
            error('CONFIG_QUANTITY' if key == 'Quantity' else 'CONFIG_SELECTION_BOUNDS',
                  f'{key} must be an integer >= {minimum}', value)
            return None
        return value.value

    def component(node, fallback, *, fixed=False):
        props = _properties(node)
        if not fixed:
            catalog_mode = 'ModelRef' in props
            inline_mode = 'Category' in props or 'Specifications' in props
            if 'Components' in props or int(catalog_mode) + int(inline_mode) != 1:
                error('CONFIG_OPTION_MODE', 'Component entry needs exactly one catalog or inline mode', node)
                return []
            if inline_mode and not ('Category' in props and isinstance(props.get('Specifications'), ast.ObjectValue)):
                error('CONFIG_OPTION_MODE', 'Inline mode requires Category and object Specifications', node)
                return []
        quantity = integer(props, 'Quantity', 1, node, 1)
        if quantity is None:
            return []
        if 'Instance' in props and 'InstancePrefix' in props:
            error('CONFIG_INSTANCE_NAME', 'Instance and InstancePrefix are mutually exclusive', node)
            return []
        if 'Instance' in props and quantity != 1:
            error('CONFIG_INSTANCE_NAME', 'Instance requires Quantity 1; use InstancePrefix for a series', node)
            return []
        name = props.get('Instance', props.get('InstancePrefix'))
        if name is not None:
            if not isinstance(name, ast.StringLiteral) or re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name.value) is None or name.value in KEYWORDS:
                error('CONFIG_INSTANCE_NAME', 'Instance names/prefixes must be nonreserved DSL identifiers', name)
                return []
            base = name.value
        else:
            base = fallback
        model = catalogs.get(id(node))
        role = 'catalog' if model else 'inline'
        result = blocks.get((id(node), role))
        if result is None:
            error('CONFIG_TYPED_PROPERTIES_MISSING', 'No typed component property block is available', node)
            return []
        category = model.category if model else (node.category.text if fixed else props['Category'].value)
        return [_Plan(node, category, model.id if model else None, result.values, quantity, base,
                      'InstancePrefix' in props or quantity > 1)]

    plans, selected = [], []
    # Check all option definitions, but expand only selected components.
    for item in computer.items:
        if isinstance(item, ast.ComponentDeclaration):
            plans.extend(component(item, item.name.text, fixed=True))
        elif isinstance(item, ast.ConfigurationGroup):
            options = [o for o in item.items if isinstance(o, ast.ConfigurationOption)]
            metadata = {p.name.text: p.value for p in item.items if isinstance(p, ast.Property)}
            low = integer(metadata, 'minSelections', 1, item, 0)
            high = integer(metadata, 'maxSelections', 1, item, 0)
            if not options:
                error('CONFIG_EMPTY_GROUP', 'Configuration groups need at least one option', item)
            if low is not None and high is not None and not low <= high <= len(options):
                error('CONFIG_SELECTION_BOUNDS', 'Expected minSelections <= maxSelections <= option count', item)
            names = chosen.get(item.name.text, set())
            available = {o.name.text for o in options}
            for name in sorted(names-available):
                error('CONFIG_UNKNOWN_OPTION', f'Unknown option {name!r} in {item.name.text!r}', item)
            if low is not None and high is not None and not low <= len(names) <= high:
                error('CONFIG_SELECTION_COUNT', f'{item.name.text!r} needs {low}..{high} selected options', item)
            for option in options:
                props = _properties(option)
                fallback = f'{item.name.text}_{option.name.text}'
                option_plans = []
                if 'Components' in props:
                    if any(key in props for key in ('ModelRef', 'Category', 'Specifications')):
                        error('CONFIG_OPTION_MODE', 'Bundle mode cannot be combined with catalog/inline mode', option)
                    if any(key in props for key in ('Quantity', 'Instance', 'InstancePrefix')):
                        error('CONFIG_BUNDLE_METADATA', 'Bundle quantities and names belong to component entries', option)
                    bundle = props['Components']
                    if not isinstance(bundle, ast.ArrayValue) or not bundle.items:
                        error('CONFIG_EMPTY_BUNDLE', 'Components must be a nonempty array', option)
                    else:
                        for i, entry in enumerate(bundle.items, 1):
                            if not isinstance(entry, ast.ObjectValue):
                                error('CONFIG_OPTION_MODE', 'Bundle entries must be component objects', entry)
                            else:
                                option_plans.extend(component(entry, f'{fallback}_{i}'))
                else:
                    option_plans = component(option, fallback)
                if option.name.text in names:
                    plans.extend(option_plans)
                    price = props.get('PriceDelta')
                    selected.append(SelectedOption(group=item.name.text, option=option.name.text, source=option,
                                                   price_delta=Decimal(price.value) if price is not None else None))
    if errors:
        return failed()
    total = sum(plan.quantity for plan in plans)
    if total > max_instances:
        error('CONFIG_INSTANCE_LIMIT', f'{total} instances exceeds the operational budget {max_instances}', computer)
        return failed()
    instances, used = [], set()
    for plan in plans:
        for index in range(1, plan.quantity+1):
            name = f'{plan.base}_{index}' if plan.series else plan.base
            if name in used:
                error('CONFIG_INSTANCE_COLLISION', f'Active instance name {name!r} collides', plan.node)
                continue
            used.add(name)
            instances.append(ComponentInstance(name=name, category=plan.category, catalog_model_id=plan.catalog_id,
                                               source=plan.node, properties=plan.properties))
    if errors:
        return failed()
    applications = {id(b.application): b.ruleset for b in typing.resolution.rulesets if b.computer is computer}
    requirements = []
    for item in computer.items:
        if isinstance(item, ast.ConstraintsBlock):
            for rule in item.items:
                if isinstance(rule, ast.RequireRule):
                    requirements.append(rule)
                else:
                    requirements.extend(applications[id(rule)].requirements)
    lookup = reference_type_lookup(instances)
    for rule in requirements:
        checked = check_expression(rule.expression, units, lookup, require_boolean=True)
        errors.extend(ConfigurationDiagnostic(code=d.code, message=d.message, span=d.span) for d in checked.diagnostics)
        if checked.deferred:
            error('CONFIG_UNRESOLVED_REFERENCE', 'Active reference typing is still deferred', rule)
    completion = check_completion(computer.model_type, instances, profile)
    if completion.status == 'profile_mismatch' or (mode == 'complete' and completion.status != 'satisfied'):
        error('CONFIG_COMPLETION_'+completion.status.upper(), '; '.join(completion.missing) or 'A matching completion profile is required', computer)
    if errors:
        return failed()
    configuration = MaterializedConfiguration(source=computer, instances=tuple(instances), selected=tuple(selected),
        requirements=tuple(requirements), completion=completion, mode=mode)
    return ConfigurationResult(configuration=configuration, diagnostics=())
