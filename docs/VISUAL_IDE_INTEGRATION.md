# Visual DSL IDE integration proposal

**PROPOSED — AWAITING APPROVAL. Documentation only, 2026-11-18.**
The owner requested integration advice and documentation. No frontend, HTTP server,
new dependencies, grammar change or subsequent implementation phase is authorized.

## Recommendation

Build a local browser-based editor with a visual component/configuration canvas,
property inspector, synchronized source preview and diagnostics panel. Keep the
existing Python engine as the authority for syntax and semantics. This is a proposed
realization of the visual DSL goal, not an already implemented visual notation.
Review the original domain-model visual example before approving screen designs.

Suggested stack, subject to dependency approval:

| Layer | Suggested choice | Why it fits |
|---|---|---|
| UI | React + TypeScript | Explicit state/data types and component-oriented forms |
| Diagram | React Flow | Custom nodes/handles and serializable layout state |
| Service | FastAPI + typed request/response models | Python wrapper around existing APIs |
| Validation | Existing hardware_dsl package | One grammar and one semantic engine |
| Catalog | Existing JSON/Mongo snapshot adapters | Reuse stable product IDs/revisions |
| Files | .dsl plus separate editor layout metadata | Keep visual layout outside language syntax |

React Flow documents [custom connection handles](https://reactflow.dev/learn/customization/handles)
and [serialization of nodes, edges and viewport](https://reactflow.dev/api-reference/types/react-flow-instance).
FastAPI documents [response validation and OpenAPI schemas](https://fastapi.tiangolo.com/tutorial/response-model/).
These features support the recommendation; they do not supply a DSL semantic engine.
Pin supported versions during an approved implementation, not based on this proposal.

An alternative is a VS Code extension/webview that calls the existing CLI. That is
useful when users already work in VS Code; a browser app is a simpler first interface
for the project's non-programmer users. A desktop wrapper can be considered later.
[Langium](https://langium.org/) is a TypeScript language-engineering/LSP framework,
but replacing the existing Python/Lark implementation with it would introduce a
second grammar/runtime. Do not undertake that migration for the first visual editor.

## Communication

```mermaid
flowchart LR
    UI[Visual editor and source preview] -->|Versioned JSON over local HTTP| API[Proposed Python service]
    API -->|DSL source and typed inputs| Engine[Existing DSL engine]
    Engine --> Catalog[JSON or Mongo snapshot]
    Engine -->|AST, diagnostics, completion and outcomes| API
    API -->|Document version and result| UI
```

The browser must not connect to MongoDB directly. Backend configuration owns credentials,
catalog revision selection and approved profile IDs. Bind a local service to loopback;
use an explicit allowed origin/session mechanism rather than assuming localhost alone
is safe. Do not let requests select arbitrary server filesystem paths or Mongo URIs.

For a desktop proof of integration, a host process can already invoke the installed
CLI with an argument array, a temporary UTF-8 source file and --format json. Capture
stdout/stderr and exit code without constructing a shell command. The CLI has no
stdin mode, and a normal browser cannot spawn it. An HTTP bridge is the recommended
browser path; it calls public Python pipeline APIs rather than invoking argparse.

Proposed endpoints, none implemented:

| Endpoint | Contract intent |
|---|---|
| GET /api/v1/capabilities | Report versions, parser limits and configured catalogs/profiles |
| GET /api/v1/catalogs/{revision}/categories | Palette categories |
| GET /api/v1/catalogs/{revision}/models | Approved search/list adapter, pagination later |
| POST /api/v1/parse | Source and documentVersion -> AST projection and diagnostics |
| POST /api/v1/validate | Source, computer, selections, mode and configured profile IDs -> report |

The existing CatalogRepository does not enumerate/search models. Implementing the
models endpoint requires a reviewed palette index or protocol extension, not a call
to a nonexistent method. Begin with an explicit index of the small starter catalog.

Example proposed validation request:

```json
{
  "documentId": "project-1",
  "documentVersion": 12,
  "source": "Desktop \"D\" { CPU Main { ModelRef: \"sample-cpu-a6\" } }",
  "computer": "D",
  "catalogRevision": "starter-samples-v1",
  "typeProfileId": "starter-types-v1",
  "completionProfileId": null,
  "mode": "draft",
  "selections": {}
}
```

Profile IDs above are proposed service aliases for configured local profiles, not
existing stored identifiers. Return the document version, catalog/profile identities,
engine/report version, stage, diagnostics, completion and ordered constraint outcomes.
Reuse CLI report concepts but define a separate versioned transport schema; do not
expose Python dataclasses as an accidental public API. Encode Decimal and oversized
integers losslessly for JavaScript consumers; never use floats for unit arithmetic.

Suggested HTTP semantics: a processed but invalid DSL returns 200 with status failed;
malformed request 422; unknown configured resource 404; stale edit conflict 409; body
limit 413; busy worker 429; unavailable dependency 503; unexpected failure 500. Final
codes and cancellation behavior require contract approval. No error should leak URIs.

## Visual concepts mapped to the language

| Visual control | Language/domain meaning |
|---|---|
| Computer container | ComputerModel declaration |
| Product card | ComponentDeclaration with ModelRef; product ID differs from instance name |
| Local definition form | Inline category/properties; never automatically persisted globally |
| Property inspector | Data-driven property types and units |
| Option group and option cards | ConfigurationGroup / ConfigurationOption |
| Bundle list and quantity control | Components entries, Quantity, Instance/InstancePrefix |
| Rules panel | Ruleset, apply and require constructs |
| Result panel | Materialized instances, completion, failures and evaluation errors |

This DSL is chiefly hierarchical/configurational, not a general dataflow graph.
Use containment and labeled relationships. An arbitrary line between CPU and board
must not silently create wiring semantics absent from the approved grammar. A visual
compatibility action needs a defined mapping to an existing require expression.

## Source/visual synchronization

Use `.dsl` text as the authoritative saved semantic document. Store viewport, node
positions, collapsed panels and stable UI IDs in a separate versioned layout file.
Do not add visual coordinates/IDs to frozen AST classes. Node positions have no effect
on validation. Runtime instances should not replace syntax declarations in the editor.

Recommended first milestone: load source, project a read-only diagram, validate and
highlight errors. Then support creation/editing of a documented subset: computers,
catalog references and properties. Add configurations/bundles and rules deliberately.
Unknown/unsupported constructs must remain visible as source-backed read-only items;
never silently delete them on save.

The current AST retains locations and numeric lexemes but not all comments/formatting.
There is no pretty-printer or guaranteed text-to-diagram-to-text round trip. Options:

1. First release: explicit visual-authoring mode generates canonical DSL with a source
   preview; external source initially opens read-only in the visual view.
2. Later: span-based edits preserve untouched source and comments, rejecting stale spans.
3. Full fidelity: introduce a separate concrete-syntax/trivia layer after design review,
   without altering the frozen AST contract silently.

Recommend option 1 initially. Define quoting/escaping, deterministic property/order
emission, units and precedence in the serializer. Verify generated text by parsing it;
never concatenate unchecked labels or accept client JSON ASTs as validated syntax.
Syntax checks should gate semantic checking, while forms may remain incomplete during
editing and show pending validation rather than fake passing hardware.

Debounce edits and attach documentVersion to every request. Reject outdated responses;
the current fail-fast parser does not provide incremental recovery. Show the last valid
diagram as stale if new source is invalid. Source spans need Unicode-to-UTF-16 conversion
in browser editors. Stable UI IDs and an external mapping link diagnostics to cards;
names alone are not stable across renames and spans alone are not stable across edits.

## Resource and deployment boundaries

The bounded parser is Windows-specific and allows one active parse per process.
Design scheduling/latest-request behavior rather than concurrent unbounded calls.
Canceling an HTTP request does not automatically terminate engine work. Non-Windows
deployment needs equivalent worker isolation or an explicitly limited trusted-input
mode. Existing parser limits do not bound catalog/semantic/report processing.
Do not expose this as a public multi-user service without that further work.

## Proposed milestones and acceptance gates

1. Approve scope, visual notation, transport and authoring/round-trip policy. No freeze
   or dependency installation is implied by this document.
2. Local service: explicit schemas, read-only configured catalogs/profiles, parse/validate
   requests, version echo, credential-safe errors and source/worker limits.
3. Read-only visualization: load the starter, display nine components and eight outcomes,
   map diagnostics, show draft/profile_missing honestly, reload without data loss.
4. Visual authoring: generate parseable DSL, preserve supported semantics and layout;
   test edits, escaping, units, selection bounds, bundles and repeated Constraints.
5. Integration checks: compatible/incompatible examples, malformed source, stale result,
   non-BMP span mapping, unknown constructs, Mongo unavailable, missing profiles and
   large-input limits. Reuse the engine suite; test the new boundary rather than copying
   every internal test. Record evidence, review, approve, and freeze only explicitly.

Open decisions: browser app versus VS Code; initial editable subset; canonical generation
versus source-preserving edits; catalog enumeration API; curated completion profiles;
worker cancellation/concurrency; local project save format and permissions. No dates,
dependency versions or implementation commitments are approved here.
