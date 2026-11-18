"""Static catalog/ruleset binding. Selected-instance references stay explicit/deferred."""
from dataclasses import dataclass, fields

from hardware_dsl.ast import nodes as ast
from hardware_dsl.catalog.repository import CatalogRepository
from hardware_dsl.domain.catalog import ComponentCategory, ComponentModel
from hardware_dsl.source import SourceSpan


@dataclass(frozen=True, slots=True, kw_only=True)
class ResolutionDiagnostic:
    code: str
    message: str
    span: SourceSpan
    related: tuple[SourceSpan, ...] = ()


class ResolutionError(Exception):
    def __init__(self, diagnostic: ResolutionDiagnostic):
        self.diagnostic = diagnostic
        super().__init__(f'{diagnostic.span.source_id}: {diagnostic.code}: {diagnostic.message}')


@dataclass(frozen=True, slots=True, kw_only=True)
class CatalogBinding:
    declaration: ast.ComponentDeclaration | ast.ConfigurationOption | ast.ObjectValue
    reference: ast.StringLiteral
    model: ComponentModel


@dataclass(frozen=True, slots=True, kw_only=True)
class CategoryBinding:
    declaration: ast.Node
    category: ComponentCategory


@dataclass(frozen=True, slots=True, kw_only=True)
class RulesetBinding:
    computer: ast.ComputerModel
    application: ast.ApplyRule
    ruleset: ast.Ruleset


@dataclass(frozen=True, slots=True, kw_only=True)
class DeferredReference:
    reference: ast.Reference
    owner: ast.ComputerModel | ast.Ruleset


@dataclass(frozen=True, slots=True, kw_only=True)
class ResolutionResult:
    program: ast.Program
    catalogs: tuple[CatalogBinding, ...]
    categories: tuple[CategoryBinding, ...]
    rulesets: tuple[RulesetBinding, ...]
    deferred: tuple[DeferredReference, ...]
    diagnostics: tuple[ResolutionDiagnostic, ...]

    @property
    def has_errors(self) -> bool:
        return bool(self.diagnostics)


def _walk(root):
    todo = [root]
    while todo:
        node = todo.pop()
        yield node
        children = []
        for field in fields(node):
            value = getattr(node, field.name)
            if isinstance(value, ast.Node):
                children.append(value)
            elif isinstance(value, tuple):
                children.extend(v for v in value if isinstance(v, ast.Node))
        todo.extend(reversed(children))


def _key(entry):
    return entry.key.text if isinstance(entry.key, ast.Identifier) else entry.key.value


def resolve_program(program: ast.Program, repository: CatalogRepository) -> ResolutionResult:
    diagnostics, catalogs, categories, rulesets, deferred = [], [], [], [], []

    def error(code, message, node, related=()):
        diagnostics.append(ResolutionDiagnostic(code=code, message=message, span=node.span, related=related))

    def index(values, name, kind):
        result = {}
        for value in values:
            key = name(value)
            existing = result.setdefault(key, [])
            if existing:
                error('RES_DUPLICATE_'+kind, f'Duplicate {kind.lower()} {key!r}', value,
                      tuple(v.span for v in existing))
            existing.append(value)
        return result

    computers = [d for d in program.declarations if isinstance(d, ast.ComputerModel)]
    index(computers, lambda d: d.name.value, 'COMPUTER')
    rule_index = index([d for d in program.declarations if isinstance(d, ast.Ruleset)],
                       lambda d: d.name.text, 'RULESET')
    # Collect every scope before binding anything: forward references are valid.
    for computer in computers:
        index([i for i in computer.items if isinstance(i, ast.ComponentDeclaration)],
              lambda i: i.name.text, 'COMPONENT')
        index([i for i in computer.items if isinstance(i, ast.ConfigurationGroup)],
              lambda i: i.name.text, 'GROUP')
    for node in _walk(program):
        if isinstance(node, ast.ConfigurationGroup):
            index([i for i in node.items if isinstance(i, ast.ConfigurationOption)],
                  lambda i: i.name.text, 'OPTION')
            index([i for i in node.items if isinstance(i, ast.Property)], lambda i: i.name.text, 'PROPERTY')
        elif isinstance(node, (ast.ComponentDeclaration, ast.ConfigurationOption)):
            index(node.properties, lambda i: i.name.text, 'PROPERTY')
        elif isinstance(node, ast.ObjectValue):
            index(node.entries, _key, 'PROPERTY')

    def registered(name, declaration, location):
        category = repository.get_category(name)
        if category is None:
            error('RES_UNKNOWN_CATEGORY', f'Unregistered category {name!r}', location)
        else:
            categories.append(CategoryBinding(declaration=declaration, category=category))

    def component(declaration, entries, declared_category=None, *, allow_bundle=False):
        properties = {}
        for key, value in entries:
            properties.setdefault(key, []).append(value)
        # Duplicates were already diagnosed: never choose one for lookup.
        def unique(key):
            values = properties.get(key, ())
            return values[0] if len(values) == 1 else None
        category_value = unique('Category')
        if declared_category is not None:
            registered(declared_category.text, declaration, declared_category)
        elif category_value is not None:
            if isinstance(category_value, ast.StringLiteral):
                registered(category_value.value, declaration, category_value)
            else:
                error('RES_CATEGORY_STRING', 'Category lookup requires a string', category_value)
        reference = unique('ModelRef')
        if reference is not None:
            if not isinstance(reference, ast.StringLiteral):
                error('RES_MODEL_REF_STRING', 'ModelRef lookup requires a string', reference)
            else:
                model = repository.get_model(reference.value)
                if model is None:
                    error('RES_UNKNOWN_MODEL', f'Unknown catalog ID {reference.value!r}', reference)
                else:
                    catalogs.append(CatalogBinding(declaration=declaration, reference=reference, model=model))
                    expected = declared_category.text if declared_category else (
                        category_value.value if isinstance(category_value, ast.StringLiteral) else None)
                    if expected is not None and expected != model.category:
                        error('RES_CATEGORY_MISMATCH', f'{model.id!r} belongs to {model.category!r}, not {expected!r}', reference)
                    metadata = {'ModelRef', 'Quantity', 'Instance', 'InstancePrefix', 'PriceDelta', 'Category', 'Components'}
                    for key in sorted(properties.keys() & ((set(model.specifications) - metadata) | {'Specifications'})):
                        # Metadata lookup keys are not replacement specifications.
                        if key != 'ModelRef':
                            for value in properties[key]:
                                error('RES_CATALOG_OVERRIDE', f'Cannot overwrite catalog specification {key!r}', value)
        bundle = unique('Components') if allow_bundle else None
        if bundle is not None:
            if not isinstance(bundle, ast.ArrayValue):
                error('RES_COMPONENTS_ARRAY', 'Components lookup requires an array', bundle)
            else:
                for entry in bundle.items:
                    if not isinstance(entry, ast.ObjectValue):
                        error('RES_COMPONENT_OBJECT', 'Bundle entry lookup requires an object', entry)
                    else:
                        # Bundle entries are component declarations, not arbitrary nested data.
                        component(entry, ((_key(p), p.value) for p in entry.entries))

    for computer in computers:
        for item in computer.items:
            if isinstance(item, ast.ComponentDeclaration):
                component(item, ((p.name.text, p.value) for p in item.properties), item.category)
            elif isinstance(item, ast.ConfigurationGroup):
                for option in item.items:
                    if isinstance(option, ast.ConfigurationOption):
                        component(option, ((p.name.text, p.value) for p in option.properties), allow_bundle=True)
            elif isinstance(item, ast.ConstraintsBlock):
                for rule in item.items:
                    if isinstance(rule, ast.ApplyRule):
                        candidates = rule_index.get(rule.ruleset.text, [])
                        if len(candidates) == 1:
                            rulesets.append(RulesetBinding(computer=computer, application=rule, ruleset=candidates[0]))
                        else:
                            error('RES_UNKNOWN_RULESET' if not candidates else 'RES_AMBIGUOUS_RULESET',
                                  f'Cannot uniquely resolve ruleset {rule.ruleset.text!r}', rule,
                                  tuple(c.span for c in candidates))
    for owner in program.declarations:
        deferred.extend(DeferredReference(reference=node, owner=owner)
                        for node in _walk(owner) if isinstance(node, ast.Reference))
    return ResolutionResult(program=program, catalogs=tuple(catalogs), categories=tuple(categories),
        rulesets=tuple(rulesets), deferred=tuple(deferred), diagnostics=tuple(diagnostics))
