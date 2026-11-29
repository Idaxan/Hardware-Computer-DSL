# Implementation and integration guide

**Current implementation reference — 2026-11-18.**
Preserve the frozen specifications and AST; this document adds no implementation contract.

## Pipeline and module ownership

```mermaid
flowchart LR
    Text[DSL text] --> Parse[Lexer and parser]
    Parse --> AST[Source AST]
    AST --> Resolve[Name and catalog resolution]
    Catalog[JSON or Mongo catalog] --> Resolve
    Resolve --> Types[Type and unit validation]
    Profiles[Type and unit profile] --> Types
    Types --> Config[Configuration materialization]
    Choices[Selections and completion profile] --> Config
    Config --> Rules[Constraint evaluation]
    Rules --> Report[Scoped result and diagnostics]
```

| Package | Responsibility |
|---|---|
| ast / source | Immutable syntax nodes and source positions; no resolved entities |
| lexer / parser | Deterministic tokens, Earley grammar, AST building and syntax errors |
| execution | Optional bounded Windows parser worker, protocol and resource enforcement |
| catalog | Read-only repository protocol, JSON and Mongo snapshot adapters |
| domain | Immutable catalog/instance records, schemas, units and data profile loading |
| validation | References, name binding, property and expression typing |
| configuration | Selection limits, bundles, quantities, naming and completion |
| constraints | Normalized expression evaluation, ruleset occurrences and outcome reporting |
| cli | Argument handling, pipeline orchestration and text/JSON reports |

Both [EBNF](../grammar/phase3.ebnf) and [CFG](../grammar/phase3.cfg) remain authoritative.
The executable [Lark grammar](../src/hardware_dsl/parser/phase3.lark) is implementation
material.

## Embed in Python

Run from the project root with the installed project environment:

```python
from pathlib import Path
from hardware_dsl.execution import parse_program_bounded
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.domain.type_profile import load_type_profile
from hardware_dsl.validation.resolution import resolve_program
from hardware_dsl.validation.program_types import validate_program_types
from hardware_dsl.configuration.engine import materialize_configuration
from hardware_dsl.constraints.engine import evaluate_constraints

folder = Path('data/starter')
program = parse_program_bounded(
    (folder / 'desktop.dsl').read_text(encoding='utf-8'),
    source_id='data/starter/desktop.dsl',
)
catalog = JsonCatalogRepository.from_file(folder / 'catalog.json')
schemas, units = load_type_profile(folder / 'types.json')
resolved = resolve_program(program, catalog)
assert not resolved.has_errors, resolved.diagnostics
typed = validate_program_types(resolved, schemas, units)
assert not typed.has_errors, typed.diagnostics
result = materialize_configuration(typed, 'Starter', {}, units=units, mode='draft')
assert not result.has_errors, result.diagnostics
report = evaluate_constraints(result.configuration, typed, units=units)
print(report.passed, report.configuration.completion.status)
```

Expected output is True and profile_missing. Assertions are demonstration gates;
applications must explicitly handle diagnostics and exceptions rather than rely on
assertions, which Python can disable. On other platforms use parse_program from
hardware_dsl.parser with the same arguments, acknowledging its in-process limits.

Keep source object identity across this pipeline: materialization and evaluation
verify provenance. Never reconstruct unrelated ASTs between stages, evaluate an
invalid partial binding, or equate AST construction with semantic validation.

MongoCatalogRepository(collection, revision) can replace the JSON repository.
The caller owns MongoClient and timeouts; a loaded snapshot works after closing the
client. Catalogs, schemas and completion profiles are separate inputs. No MongoDB
knowledge belongs in syntax nodes or parser productions.

## Contracts that an IDE adapter must preserve

- Source spans use zero-based Unicode character offsets and one-based line/column;
  end offsets are exclusive. Browser/editor offsets may use UTF-16 code units and need
  conversion, especially around emoji/non-BMP characters.
- NumberLiteral retains lexeme and unresolved unit; semantic values use exact ints
  and Decimal. Do not send these through JavaScript floating-point arithmetic.
- CLI JSON report_version 1 is a display/report envelope. Decimal is tagged as
  {"decimal":"..."}; there is no supported public JSON-to-AST input decoder.
- Requirements preserve all Constraints blocks and application occurrences. False
  outcomes and evaluation errors are distinct. Rounding information is available.
- ComponentCategory, catalog ComponentModel and materialized ComponentInstance are
  separate concepts. Quantities create instances; catalog IDs remain reusable.
- Draft/completion status must remain visible. Completion checks only supplied
  category/capability criteria; undeclared compatibility rules cannot be inferred.

## Extension boundaries

Add categories/properties/units through catalog/profile data. Register a profile
before claiming a new property is semantically supported; parsing an identifier does
not register it. Stable product IDs must not be reused for different products.
Seed data is explicitly fictional. Verified vendor data needs provenance and a
curation process before real purchasing/assembly claims.

The repository interface exposes categories(), get_category(name), get_model(id).
It has **no model enumeration/search method**. A visual palette can initially index
the known validated starter JSON outside that protocol; a general searchable catalog
service needs an approved interface/design extension. Do not access private repository
dictionaries or assume Mongo stores each product as a document.

For new syntax, first seek approval to amend the frozen grammar and AST. For UI/service
work, add an adapter without moving semantic rules into frontend code. A separate
[IDE Step 1](IDE_STEP_1_IMPLEMENTATION.md) now provides a local parsing HTTP adapter
for review. No language server, formatter, visual serializer or editor-project
persistence exists yet.

## Development verification

Use the focused tests for the packages changed; rerun relevant downstream integration
checks. CLI checks: `.venv311/Scripts/python.exe -m pytest tests/cli -q`.
The historical 21-case prototype remains a reference, not proof of production parsing.
Step reports document exact runtimes, counts and skipped checks; do not add their
overlapping totals. Local Mongo tests require explicit test URI configuration and use
a temporary unique collection. Never run destructive tests against production data.

The current engine has Windows bounded parsing but no whole-pipeline resource bound,
incremental parse service or concurrent validation scheduler. The execution service
admits one active bounded parse per process. IDE/service scheduling, stale-result
rejection and cancellation need deliberate design before live-edit validation.

See [documentation index](DOCUMENTATION_INDEX.md) for every design, approval and test
record; [visual IDE proposal](VISUAL_IDE_INTEGRATION.md) describes the next integration.
