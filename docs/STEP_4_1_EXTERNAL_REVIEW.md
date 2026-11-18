# Step 4.1 external architecture review

Prepared 2026-11-17. **NOT APPROVED, NOT FROZEN.** Step 4.2 has not begun.
This package is a review snapshot, not a production compiler release.

## Test evidence and environment

The installed-runtime query `py -0p` lists only Python 3.15 (Python 3.15.2).
Standard local Python installation directories likewise did not reveal Python 3.11.
**Python 3.11 runtime compatibility remains unverified.** No interpreter was installed.

Rerun in the existing project-local environment:

```text
.venv\Scripts\python.exe -m pytest -q
28 passed in 0.42s
```

The earlier verification report is retained as historical Step 4.1 evidence; this
note records the external-review preparation run. Setup commands are in README.md.
After extracting, create a fresh venv and install the package from the extracted
root. Do not reuse an editable installation pointing to the original checkout.

## Test provenance

Both files under tests/ were newly authored in Step 4.1:

| File/test | Collected items | Provenance |
|---|---:|---|
| tests/test_ast.py | 16 | New AST/source-span contract tests, including parameterized cases |
| test_project.py::test_packages_import | 10 | New package import smoke tests |
| test_project.py::test_pinned_development_dependencies_match_project | 1 | New dependency consistency check |
| test_project.py::test_historical_probe_reference | 1 | New wrapper executing the unchanged historical probe |

Thus 27 collected items exercise new foundation contracts and one runs the historical
syntax reference. The wrapper executes all 21 original cases from
prototype/step36_grammar_probe.py and asserts its mismatch list and summary.
Those 21 cases are unchanged, not new production-parser tests. They matched all
expectations during this run. They are not 21 additional pytest items.

## AST-to-grammar review

Reviewed against both frozen grammar companions and the existing AST contract.

| AST classes | Approved production or role |
|---|---|
| Program | Program, repeated TopLevelDeclaration |
| ComputerModel | ComputerModel, ModelType, ordered ModelItem list |
| ComponentDeclaration | Component |
| Property | Property |
| ConfigurationGroup | ConfigGroup, ordered ConfigItem list |
| ConfigurationOption | ConfigOption |
| Ruleset | Ruleset, RequireRule list |
| ConstraintsBlock | ConstraintsBlock, ConstraintItem list |
| RequireRule, ApplyRule | Corresponding constraint productions |
| Identifier | Identifier token; also Unit spelling |
| StringLiteral | String token/value |
| NumberLiteral | Number with optional Unit |
| BooleanLiteral, NullLiteral | Boolean and Null |
| ArrayValue | Array; recursive Value items |
| ObjectValue, ObjectEntry | Object and ObjectProperty |
| Reference | Reference path |
| BinaryExpression | Comparison, additive and multiplicative operations |
| UnaryExpression | UnaryExpression prefixes |
| GroupedExpression | Parenthesized PrimaryExpression |
| Node, Literal | Implementation bases, not additional language productions |
| SourcePosition, SourceSpan | Diagnostic metadata, not language productions |

The Value/Expression unions preserve the distinction between property objects and
expression primaries. Objects may occur within array literals, but not directly as
expression primaries. Model names remain strings, categories remain identifiers,
and model items/constraints remain ordered. Rulesets contain require rules, not apply
rules. Empty grammar productions and duplicate source entries remain representable.

No missing construct or domain-validation coupling was found in this representational
review. AST code imports only standard-library helpers and the source-span module.
It does not query repositories, check registered categories/units, infer selection
defaults, normalize measurements, resolve aliases or evaluate constraints. The only
constructor checks are source-location structural checks. NumberLiteral retains exact
Decimal/int data, original spelling and an unresolved optional unit.

This is not proof that every constructed AST is syntactically legal. Annotations are
not runtime enforced. Reference does not enforce its two-segment minimum; model/operator
Literal aliases do not reject arbitrary strings at runtime; BinaryExpression can be
manually nested into forbidden chained comparisons; mutable values can be passed against
tuple annotations. The future parser must enforce grammar shape and precedence. Reviewers
should decide whether trusted-constructor contracts suffice or whether an independent
structural AST checker is desirable. Domain validation must remain separate either way.

V1 keyword rejection and V2 deterministic boundaries remain parser/lexer obligations.
V3 workstation migration remains outstanding. V4 blocks are representable, but their
conjunction and failure/error distinction are not yet executable or production-tested.

## Unresolved architecture decisions

- Trusted AST construction versus additional structural checking; semantic record identity.
- Exact escape/numeric spelling rules, signed-token handling, V2 adapter, diagnostic
  recovery and final Earley/LALR choice with conflict/conformance evidence.
- JSON catalog schema, stable ID contract, namespace collisions and alias precedence.
- Registry/profile contents, unknown-property policy, decimal precision/rounding and
  the permitted arithmetic operation matrix.
- Selection input format, deterministic generated instance names, completion profiles.
- Repeated ruleset-application reporting and continuation after independent errors.
- Serialization/versioning, CLI output/exit policy, MongoDB parity, performance budgets,
  transitive dependency locking and Python 3.11 CI/runtime testing.

See STEP_4_1_ARCHITECTURE.md for acceptance gates. None of these authorizes a frozen
language revision or Step 4.2 implementation.

## Package contents and exclusions

All requested review documents, complete source/test content (except caches and empty
.gitkeep placeholders), project metadata, development requirements, AGENTS.md and README.md
are included. Supporting copies of the unchanged EBNF/CFG, frozen Phase 3 specification
and V1-V4 report, current Phase 4 planning document, and unchanged prototype are included
to make the review and test dependency self-contained. Historical PDFs are not included.

The archive uses explicit inclusion of reviewed text files, excluding .venv, .git,
__pycache__, bytecode, test caches, egg-info, credentials, private configuration and
other generated files. MANIFEST.sha256 records the packaged file hashes (excluding
the manifest itself). ZIP integrity and each payload's equality to its source file
are verified after creation. Frozen source files are not edited. No commit is made.
