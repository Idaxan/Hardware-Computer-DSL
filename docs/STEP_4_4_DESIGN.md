# Step 4.4 - Semantic types and units

Status: IMPLEMENTED AND APPROVED; focused checks passed. See STEP_4_4_APPROVAL_RECORD.md.

## Design

Add immutable type/property schemas and linear unit registries under domain;
validation consumes existing ASTs and Step 4.3 bindings without modifying them.
Registry entries are caller-supplied data, not lexer keywords. Provide a JSON-loaded
illustrative profile for tests/examples; it is not a comprehensive approved hardware
catalog or a completion profile.

Type kinds: string, integer, decimal, boolean, null, quantity, array and object.
Decimal properties accept integer promotion; integer properties require integer
values (bool is not a number). Arrays validate every element; object schemas validate
their declared fields. Nullable properties explicitly admit null. Unknown properties
are errors, including nested objects. Required fields are explicit schema data;
missing fields are not inferred as hardware completion failures.

Unit definitions have exact case-sensitive symbol, dimension and positive Decimal
factor to the dimension's canonical unit. Only linear conversions are supported.
Every dimension names one registered canonical symbol with factor 1. No affine
temperature conversion or compound-unit algebra. Normalize using a local Decimal
context: precision 34, ROUND_HALF_EVEN. Do not change the process-global context.
Retain original values/lexemes/units and separately record canonical magnitude,
unit, dimension, inferred-unit and rounding flags. Nonfinite/range failures are
diagnostics. Binary floats are not silently accepted as exact catalog decimals.

Omitted property units are inferred only when that PropertySpec explicitly opts in.
Bare expression numbers always stay unitless. A JSON catalog quantity uses the
existing fixture convention `{ "value": number, "unit": "symbol" }`; interpret
that shape only for a quantity-typed property, not for arbitrary objects.

Expression type checking is separate from evaluation. Add/subtract and ordering
need compatible numeric dimensions. Multiply allows scalar/scalar and either order
of quantity/scalar; divide allows scalar/scalar or quantity/scalar. Quantity/quantity
and scalar/quantity division are rejected (no compound-unit rules approved).
Unary signs need numeric operands. Equality accepts compatible scalar types,
nullable/null and compatible arrays; object equality is unsupported. Membership
requires an array with a compatible element type. Empty arrays have an unconstrained
element type; heterogeneous arrays remain representable but cannot establish a
single compatible membership type. A require must type as boolean.

Reference types come from an explicit caller callback. Without that context they
are deferred, never inferred from unselected options. Validate independently known
literal/operator errors while deferring dependent checks. Static program validation
checks fixed/inline/catalog specifications and configuration metadata types; it
does not validate selection ranges, quantities' positivity, modes or completion.
All Constraints blocks/rulesets are type-visited without evaluating their truth.

## Focused acceptance

Test conversion, dimension/unknown-unit errors, explicit inference, preservation,
Decimal isolation/rounding, property/nested/array typing, unknown/missing properties,
catalog and inline integration, arithmetic/membership/require types and deferred
references. Run new tests plus affected AST/parser/resolution regressions on Python
3.11; run new tests on the newer installed runtime. No repeated resource benchmarks.
Verify frozen files and prior implementation bytes before packaging.

Stop after Step 4.4. Selection/materialization and constraint evaluation remain
Steps 4.5/4.6 and are not authorized. Success here is not hardware compatibility.
