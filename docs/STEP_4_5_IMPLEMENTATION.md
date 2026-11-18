# Step 4.5 - Configuration engine

**Status: COMPLETE AND APPROVED for delivered scope.**
See STEP_4_5_APPROVAL_RECORD.md. Step 4.6 has not begun.

## Modules

| Module | Responsibility |
|---|---|
| domain/instances.py | Immutable materialized ComponentInstance records |
| configuration/engine.py | Selection validation, option plans, quantities, names and atomic materialization |
| configuration/references.py | Active-instance views and reference type lookup |
| configuration/completion.py | Explicit completion profiles, graphics alternatives and JSON loading |

Existing grammar, AST, catalog, name/type validation and execution modules remain
unchanged. No new dependencies or interpreter installations are needed. This step
does not implement the CLI, persistence or a constraint evaluator.

## Example

From the project root in the existing environment:

```python
from hardware_dsl.parser import parse_program
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.domain.type_profile import load_type_profile
from hardware_dsl.validation.resolution import resolve_program
from hardware_dsl.validation.program_types import validate_program_types
from hardware_dsl.configuration.engine import materialize_configuration

catalog = JsonCatalogRepository.from_file("tests/fixtures/catalog/demo_catalog.json")
schemas, units = load_type_profile("tests/fixtures/types/demo_profile.json")
program = parse_program('''
Desktop "Example" {
    CPU Main {ModelRef: "cpu-demo"}
    Config Memory {
        Kit {Components: [{ModelRef: "ram-demo", Quantity: 2, InstancePrefix: "RAM"}]}
    }
    Constraints {require CPU.TDP > 0 W else "Invalid power"}
}
''', source_id="example.dsl")
typed = validate_program_types(resolve_program(program, catalog), schemas, units)
result = materialize_configuration(
    typed, "Example", {"Memory": ["Kit"]}, units=units, mode="draft")
assert not result.has_errors
config = result.configuration
print([instance.name for instance in config.instances])  # Main, RAM_1, RAM_2
print(config.completion.status)                          # profile_missing
print(config.constraints_evaluated)                      # False
```

Use the same unit registry as the typing stage. An error result has no configuration;
no partial materialization is returned. Diagnostics carry codes/messages and source
spans where applicable. Completed-mode requests require a supplied matching profile
whose checks pass. Draft mode permits missing/incomplete hardware profiles but does
not relax selection counts or declaration validity.

## Selection, modes and quantities

Selection input is an exact group-name to option-name-sequence mapping. Unknown
groups/options, repeated choices and scalar-string lists are errors. Missing groups
select nothing; there is no automatic fallback selection. Bounds both default to 1
and obey 0 <= minSelections <= maxSelections <= numberOfOptions. Empty groups fail.

All definitions in the selected computer are structurally checked, including
unselected options. Options use exactly one of catalog ModelRef, a nonempty Components
bundle, or Category plus object Specifications. Bundle entries are single catalog or
inline components. Nested bundles are rejected. Quantity defaults to 1 and must be
a positive integer. On a bundle wrapper, Quantity/Instance/InstancePrefix are rejected:
put them on entries so there is no ambiguous multiplication or naming rule.

PriceDelta is recorded once per selected option, separately from intrinsic hardware.
It is not multiplied by component quantity or summed into a total price here.
Selection-input order does not change output: declarations/options/bundle entries
are materialized in source order.

## Deterministic names

Instance and InstancePrefix are mutually exclusive. Instance requires quantity 1.
They must use nonreserved DSL identifier spelling. Explicit Instance metadata supplies
the actual active name, including on a fixed declaration; otherwise the declaration
identifier is the fixed fallback. References use the resulting active names.

| Source | No naming metadata, quantity 1 | Larger quantity |
|---|---|---|
| Fixed `CPU Main` | Main | Main_1, Main_2, ... |
| Option O in group G | G_O | G_O_1, G_O_2, ... |
| Bundle entry 2 in option O/group G | G_O_2 | G_O_2_1, G_O_2_2, ... |

InstancePrefix P always yields P_1 ... P_N, even for a single component. Explicit
or generated collisions with fixed or other selected hardware are errors; no silent
overwriting, deduplication or renaming occurs. Unselected alternatives do not create
active-name collisions. Catalog identity and source provenance remain separate from
each instance's name; instances share immutable typed values, not mutable products.

The engine sums selected quantities before allocating instances. The default
`max_instances=10000` is a caller-configurable operational budget, not a language
quantity maximum. CONFIG_INSTANCE_LIMIT is distinct from CONFIG_QUANTITY and no
quantity is truncated. This does not make the in-process engine memory-isolated.

## Active references and applicable requirements

Active views expose intrinsic properties and a convenience Specifications wrapper.
An actual intrinsic field named Specifications takes precedence over that wrapper.
Both direct and nested paths therefore preserve existing properties without overwrites.
Names/category aliases use the unchanged Step 4.3 ambiguity rules. Reference types
come from normalized TypedValues; a JSON measurement's transport fields do not become
object properties of the semantic quantity.

The engine retains every inline requirement and every applied ruleset occurrence
across all Constraints blocks in source order. Repeated apply statements are not
collapsed. It rechecks their types using actual active instances, so missing/ambiguous
aliases and incompatible measured offsets are reported before handing off to Step 4.6.
No requirements are evaluated: even a literal false requirement remains unevaluated.
Empty ruleset semantic checks and runtime expression failures belong to the next stage.

## Completion data and limitations

CompletionProfile defines category minimum counts and named capabilities. A capability
is satisfied by any listed alternative: category presence or an exact Boolean property
flag on an instance of that category. This is a limited completion-data check, not
execution of DSL constraint expressions. The JSON loader accepts schema_version 1
and an array of named profiles; it rejects malformed records and duplicates.

`tests/fixtures/configuration/illustrative_completion_profiles.json` supplies separate
Desktop/Laptop examples. Their vocabulary is informed by the historical domain PDF,
page 3, which lists motherboard/CPU/RAM/SSD minima and discusses integrated/discrete
graphics. Frozen Phase 3 requires data-driven completion and graphics capability;
the examples model a GPU instance OR a CPU IntegratedGraphics Boolean flag.
These are illustrative profile choices, not authoritative vendor/completion data.
The existing demo catalog/type profile is intentionally not expanded into a full
hardware ontology. Applications must register matching categories and Boolean fields.

No Server profile is invented. Completion reports are profile_missing,
profile_mismatch, incomplete or satisfied. Mismatched profiles always error; complete
mode also rejects missing/incomplete profiles. Draft mode may return those missing/
incomplete states explicitly. Satisfied means the supplied profile passed, not that
the computer is compatible or fully validated. `constraints_evaluated` remains False.

No constraint execution, MongoDB, CLI or universal resource/performance guarantee is
claimed. Stop before Step 4.6 unless explicitly authorized.
