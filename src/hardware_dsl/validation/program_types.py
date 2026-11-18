"""Type-check resolved declarations without materializing configurations."""
from dataclasses import dataclass
from types import MappingProxyType

from hardware_dsl.ast import nodes as ast
from hardware_dsl.domain.types import PropertySpec, SchemaRegistry, STRING, INTEGER, DECIMAL
from hardware_dsl.domain.units import UnitRegistry
from .resolution import ResolutionResult
from .property_types import PropertyValidation, TypeDiagnostic, diagnostic, validate_property_block, validate_properties, validate_catalog_model
from .expression_types import ExpressionTyping, check_expression

METADATA = MappingProxyType({name: PropertySpec(type=type_) for name, type_ in {
    'ModelRef': STRING, 'Category': STRING, 'Quantity': INTEGER, 'Instance': STRING,
    'InstancePrefix': STRING, 'PriceDelta': DECIMAL,
}.items()})
GROUP_METADATA = MappingProxyType({name: PropertySpec(type=INTEGER) for name in ('minSelections', 'maxSelections')})


@dataclass(frozen=True, slots=True, kw_only=True)
class TypedBlock:
    source: ast.Node
    role: str
    result: PropertyValidation


@dataclass(frozen=True, slots=True, kw_only=True)
class TypedRequirement:
    source: ast.RequireRule
    result: ExpressionTyping


@dataclass(frozen=True, slots=True, kw_only=True)
class ProgramTyping:
    resolution: ResolutionResult
    blocks: tuple[TypedBlock, ...]
    requirements: tuple[TypedRequirement, ...]
    diagnostics: tuple[TypeDiagnostic, ...]

    @property
    def has_errors(self) -> bool:
        return bool(self.diagnostics)

    @property
    def deferred_references(self) -> tuple[ast.Reference, ...]:
        return tuple(ref for requirement in self.requirements for ref in requirement.result.deferred)


def validate_program_types(resolution: ResolutionResult, schemas: SchemaRegistry, units: UnitRegistry) -> ProgramTyping:
    if resolution.has_errors:
        return ProgramTyping(resolution=resolution, blocks=(), requirements=(), diagnostics=(
            diagnostic('TYPE_RESOLUTION_REQUIRED', 'Resolve name/catalog errors before program typing', resolution.program),))
    blocks, requirements, errors = [], [], []
    bindings = {id(binding.declaration): binding.model for binding in resolution.catalogs}
    catalog_results = {}

    def add(source, role, result):
        blocks.append(TypedBlock(source=source, role=role, result=result))
        errors.extend(result.diagnostics)

    def component(node, entries, fixed_category=None, *, option=False):
        props = dict(entries)  # duplicates have already failed name resolution
        metadata = {key: value for key, value in props.items() if key in METADATA}
        add(node, 'metadata', validate_property_block(metadata, METADATA, units))
        model = bindings.get(id(node))
        if model is not None:
            if model.id not in catalog_results:
                catalog_results[model.id] = validate_catalog_model(model, schemas, units)
            add(node, 'catalog', catalog_results[model.id])
            for key in props.keys() - METADATA.keys() - {'Components'}:
                errors.append(diagnostic('TYPE_CATALOG_INLINE_PROPERTY', f'Catalog-backed declaration cannot add intrinsic property {key!r}', props[key], (key,)))
        elif fixed_category is not None:
            add(node, 'inline', validate_properties(fixed_category,
                {key: value for key, value in props.items() if key not in METADATA}, schemas, units))
        else:
            for key in props.keys()-METADATA.keys()-{'Specifications', 'Components'}:
                errors.append(diagnostic('TYPE_UNKNOWN_PROPERTY', f'Unknown option/bundle metadata {key!r}', props[key], (key,)))
            specs, category = props.get('Specifications'), props.get('Category')
            if specs is not None:
                if not isinstance(specs, ast.ObjectValue):
                    errors.append(diagnostic('TYPE_MISMATCH', 'Specifications must be an object', specs, ('Specifications',)))
                elif not isinstance(category, ast.StringLiteral):
                    errors.append(diagnostic('TYPE_CATEGORY_REQUIRED', 'Specifications typing needs a Category string', specs))
                else:
                    add(node, 'inline', validate_properties(category.value, specs, schemas, units))
        if option and isinstance(props.get('Components'), ast.ArrayValue):
            for entry in props['Components'].items:
                if isinstance(entry, ast.ObjectValue):
                    component(entry, ((p.key.text if isinstance(p.key, ast.Identifier) else p.key.value, p.value)
                                      for p in entry.entries))

    def requirement(node):
        result = check_expression(node.expression, units, require_boolean=True)
        requirements.append(TypedRequirement(source=node, result=result))
        errors.extend(result.diagnostics)

    for declaration in resolution.program.declarations:
        if isinstance(declaration, ast.Ruleset):
            for rule in declaration.requirements:
                requirement(rule)
            continue
        for item in declaration.items:
            if isinstance(item, ast.ComponentDeclaration):
                component(item, ((p.name.text, p.value) for p in item.properties), item.category.text)
            elif isinstance(item, ast.ConfigurationGroup):
                add(item, 'group_metadata', validate_property_block(
                    tuple(p for p in item.items if isinstance(p, ast.Property)), GROUP_METADATA, units))
                for option in item.items:
                    if isinstance(option, ast.ConfigurationOption):
                        component(option, ((p.name.text, p.value) for p in option.properties), option=True)
            elif isinstance(item, ast.ConstraintsBlock):
                for rule in item.items:
                    if isinstance(rule, ast.RequireRule):
                        requirement(rule)
    return ProgramTyping(resolution=resolution, blocks=tuple(blocks), requirements=tuple(requirements), diagnostics=tuple(errors))
