# Step 4.3 - Catalog and name resolution

**Status: COMPLETE AND APPROVED for delivered scope.**
See STEP_4_3_APPROVAL_RECORD.md. Step 4.4 has not begun.

## Delivered modules

| Module | Responsibility |
|---|---|
| domain/catalog.py | ComponentCategory and reusable ComponentModel records; deeply immutable raw catalog data |
| catalog/repository.py | Read-only CatalogRepository protocol and structured CatalogError |
| catalog/json_repository.py | Version-1 JSON loading, shape/identity checks and exact lookup |
| validation/resolution.py | Scope collection, catalog/category/ruleset bindings, source diagnostics and explicit deferred references |
| validation/references.py | Lookup against supplied active instances, category ambiguity and nested properties |

All existing source files, AST constructors, grammar and parser behavior remain
unchanged. Public APIs are imported from these modules; historical namespace
`__init__.py` files were preserved. No new dependency, installation, database write,
interpreter change or production CLI was needed.

## Using the static resolver

Run from the project root with the existing editable environment:

```python
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.parser import parse_program
from hardware_dsl.validation.resolution import resolve_program

catalog = JsonCatalogRepository.from_file("tests/fixtures/catalog/demo_catalog.json")
program = parse_program('''
Desktop "Example" {
    CPU Main {ModelRef: "cpu-demo"}
    Constraints {apply SocketCheck}
}
Ruleset SocketCheck {require Main.Socket == "ExampleSocket" else "Wrong socket"}
''', source_id="example.dsl")
result = resolve_program(program, catalog)
print(result.has_errors)       # False: static name checks succeeded
print(len(result.catalogs))    # 1
print(len(result.rulesets))    # 1: forward apply resolved
print(len(result.deferred))    # 1: requires an active instance view later
```

`has_errors == False` does not mean hardware compatibility was validated. Consumers
must check diagnostics before using partial bindings. Even an invalid declaration
may have a catalog lookup binding for diagnostic context; it is not authorization
to materialize that declaration. The original Program and all syntax remain intact.

## JSON catalog contract

The demo fixture contains synthetic products, not a real vendor catalog or a
completion profile. Its data format is documented in STEP_4_3_DESIGN.md. IDs are
author-supplied, exact and stable within repository snapshots. The repository is
read-only: no insert/update/implicit-inline-persistence method exists. Names may
change between snapshots without deriving or changing IDs; external authors remain
responsible for not reusing an ID for a different product.

Decimal JSON values use Decimal. Mapping/list containers are copied into immutable
mapping proxies/tuples, including nested specifications. Units and property schemas
are not interpreted. The optional manufacturer string is retained; manufacturer
registry relationships require future approved data and validation.

Malformed JSON/schema data raises CatalogError with a code/location. File I/O and
UTF-8 decoding failures remain loading failures, not DSL source errors. Catalog
files are local application data; the parser's bounded-worker service does not
apply resource limits to catalog loading or resolution.

## Names and deferred references

The resolver collects declarations before binding uses. Duplicate model, ruleset,
component, group, option and property names have source spans and related locations.
Separate namespaces follow the frozen Phase 3 scope rules; an option name may recur
in another group, and fixed component/group names occupy separate namespaces.

All Constraints blocks and every apply are retained. Requirements are not evaluated
or collapsed. References inside reusable rulesets are deferred at definition scope,
not permanently bound to the first computer applying the ruleset. Missing or duplicate
ruleset targets produce errors; no candidate is silently selected.

ModelRef is resolved only in fixed component declarations, options and direct bundle
entries. ModelRef inside arbitrary intrinsic objects stays ordinary data. Local
inline Category/Specifications data stays in the AST. Existing catalog specifications
are never merged with inline data; explicit Specifications replacements and known
intrinsic-property overrides are diagnosed. Unknown-property policy and full option
mode/quantity/selection checks remain later-stage responsibilities.

`resolve_reference(reference, instances)` accepts explicit immutable
`ActiveInstanceView(name=..., category=..., properties=...)` records. Exact instance
names and category aliases contribute candidates. A name/category match to the same
instance is unique; matches to different instances are ambiguous. Duplicate active
names are errors. This conservative collision rule avoids undocumented precedence.
The function walks mappings and AST ObjectValues, reports missing/ambiguous property
paths, and returns the original value without evaluation or unit normalization.

The caller supplies effective properties, including any nested Specifications view.
No property flattening, model merging, option selection, quantity expansion or
fallback instance naming is performed. Step 4.5 can supply that active view later.

## Remaining boundaries

Step 4.4 must address property schemas, semantic typing, units and unknown-property
policy. Step 4.5 must address option modes, selection/quantity rules, instance
materialization and completion profiles. Step 4.6 must evaluate all applicable
requirements. MongoDB and the CLI remain later work. None is authorized by closing
Step 4.3. The current implementation does not claim complete workstation validation.
