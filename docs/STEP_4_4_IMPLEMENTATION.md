# Step 4.4 - Semantic type and unit validation

**Status: COMPLETE AND APPROVED for delivered scope.**
See STEP_4_4_APPROVAL_RECORD.md. Step 4.5 has not begun.

## Modules and APIs

| Module | Responsibility |
|---|---|
| domain/types.py | TypeSpec, PropertySpec, SchemaRegistry and primitive types |
| domain/units.py | UnitDefinition, UnitRegistry, Measurement and UnitError |
| domain/type_profile.py | Explicit version-1 JSON schema/unit profile loader |
| validation/property_types.py | Property/catalog typing and preserved/normalized values |
| validation/expression_types.py | Expression type inference and Boolean require checks |
| validation/program_types.py | Integration with Step 4.3 resolution and declaration metadata |

All existing production modules, AST contracts and grammar are unchanged. New code
uses the standard library and installed project environment. No dependencies,
interpreter installations, database operations or CLI commands were introduced.

## Example

From the project root:

```python
from hardware_dsl.domain.type_profile import load_type_profile
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.parser import parse_program
from hardware_dsl.validation.resolution import resolve_program
from hardware_dsl.validation.program_types import validate_program_types

schemas, units = load_type_profile("tests/fixtures/types/demo_profile.json")
catalog = JsonCatalogRepository.from_file("tests/fixtures/catalog/demo_catalog.json")
program = parse_program('''
Desktop "Example" {
    CPU Main {TDP: 0.125 kW CoreCount: 8}
    Constraints {require Main.TDP > 0 W else "Invalid power"}
}
''', source_id="example.dsl")
typed = validate_program_types(resolve_program(program, catalog), schemas, units)
print(typed.has_errors)                  # False
print(len(typed.deferred_references))     # 1: active-reference context is still needed
inline = next(block for block in typed.blocks if block.role == "inline")
power = inline.result.values["TDP"]
print(power.value.value, power.value.unit)  # Decimal('125.000'), W
print(power.original.lexeme)             # 0.125; original AST is unchanged
```

`validate_properties(category, properties, schemas, units)` also works on AST
properties/ObjectValues or raw catalog mappings. `validate_catalog_model` validates
one immutable catalog product. `validate_property_block` accepts an explicit field
schema for callers needing nested or metadata validation.

Results can contain partial successful fields; consumers must check diagnostics.
Program typing refuses unresolved name/catalog errors with TYPE_RESOLUTION_REQUIRED.
It does not reinterpret resolution success as hardware compatibility.

## Schema and unit decisions

The JSON profile contains `schema_version`, `units`, `canonical` and `categories`.
Each category maps property names to records with a `type` and optional `required`
and `infer_unit` flags. Type records carry `kind`, optional `nullable`, a quantity
`dimension`, an array `element`, or object `properties`. See the fixture for examples.
Duplicate JSON keys, unknown record fields, unsupported versions, invalid unit
factors/canonical definitions and unregistered schema dimensions are rejected.

The demo profile is illustrative, not a complete hardware property registry or
computer completion profile. It covers the synthetic Step 4.3 catalog and explicit
testing examples. New categories/properties/units are data; no lexer changes are
needed. Missing category schemas and unknown properties are errors. Nested object
schemas are strict too. All required fields and nullability are explicitly declared.

Integer properties require actual integers; bool and Decimal('8.0') are not accepted
as integers. Decimal fields promote integers exactly. Arrays check each element.
Raw catalog floats are rejected rather than silently introducing binary rounding.
Type flags do not implement domain ranges such as positive Quantity.

Units are case-sensitive linear scale factors to a named canonical dimension unit.
Canonical factors must equal 1; all factors must be positive finite Decimal values.
No affine conversions or compound-unit algebra are supplied. The fixture explicitly
distinguishes GB and GiB. Quantity-shaped JSON objects are interpreted only under
quantity property schemas, preserving ordinary object semantics elsewhere.

Normalization uses a fresh local Decimal context with precision 34 and ROUND_HALF_EVEN;
global precision and flags remain unchanged. Measurement records retain original
number/unit, normalized value/unit/dimension, whether inference occurred and whether
rounding occurred. TypedValue retains the original AST node or immutable raw value.
Decimal range/invalid-number failures are diagnostics. Non-measured Decimal assignments
remain exact; expression arithmetic is not executed in this step.

Missing units are inferred only on a quantity property whose schema explicitly sets
`infer_unit: true`. Quantity array elements require explicit units. Bare expression
numbers are always scalars, even if a related property permits canonical inference.

## Expression and program behavior

`check_expression(expression, units, reference_type=None, require_boolean=False)`
returns the inferred type, deferred references and diagnostics. A supplied callback
must return a TypeSpec for each Reference, or may raise the Step 4.3 ResolutionError.
Without a callback, reference-dependent checks remain deferred; independently known
bad operands still produce diagnostics. The program validator deliberately supplies
no active-instance callback: selection-dependent aliases must not bind prematurely.

The operation matrix is in STEP_4_4_DESIGN.md. Measured addition/subtraction/ordering
requires compatible dimensions. Scaling supports quantity times scalar in either
order and quantity divided by scalar. Quantity/quantity division is not introduced.
Membership supports compatible arrays; object equality is unsupported. Require
expressions must have Boolean type once their type is known.

No truth values or arithmetic results are computed. For example, `1 / 0 > 2` has
Boolean type here; division-by-zero is still a runtime error for Step 4.6, never a
false requirement. All ruleset definitions and inline requirements in all Constraints
blocks are visited. Applied ruleset bindings remain in the unchanged resolution result.

Fixed and inline specifications, referenced catalog products and configuration
metadata receive type checks. Catalog-backed declarations cannot add intrinsic
properties inline. Metadata strings, integer quantities/selection counts and Decimal
PriceDelta are checked, but selection ranges, positive quantities, exact option modes,
nonempty groups/bundles and generated instance names remain later-stage checks.

## Limits and next boundary

No automatic option selection/materialization, constraint evaluation, completion,
MongoDB or CLI. Unresolved active-reference types require later context and rechecking.
The sample profile does not establish full migrated-workstation validity. Catalog
and profile data need application curation; no comprehensive vendor/unit ontology
was invented. Parsing resource limits do not bound this in-process validation layer.
Stop before Step 4.5 unless the owner authorizes it.
