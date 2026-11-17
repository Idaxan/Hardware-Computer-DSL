# Computer Hardware DSL — Local Development Handoff

This project package contains the frozen **Phase 3 Language Interface** baseline (both EBNF and CFG), the approved **Step 3.6 verification report**, two historical source PDFs, a 21-case temporary syntax probe, and a proposed Phase 4 implementation plan.

**Important:** This is a documentation and setup package, **not yet a complete DSL compiler**. Phase 4 implementation is unapproved at the time this package was prepared.

## Directory guide

```text
AGENTS.md                           Codex project instructions and approval gates
README.md                           This setup guide
requirements-dev.txt                Lark version used for probe reproducibility
docs/PHASE3_LANGUAGE_INTERFACE.md   Frozen consolidated specification
docs/STEP_3_6_VERIFICATION.md       Frozen V1–V4 report
docs/PHASE4_PROPOSAL.md             Proposed next phase, not approved
grammar/phase3.ebnf                 EBNF grammar
grammar/phase3.cfg                  Equivalent CFG grammar
prototype/step36_grammar_probe.py   21-case syntax-only prototype
references/*.pdf                    Original project documents
src/hardware_dsl/                   Reserved for approved implementation
tests/                              Reserved for approved implementation tests
```

## A. Run the syntax probe locally (Windows PowerShell)

Install Python 3.11+ and VS Code. Open PowerShell **in the extracted project directory**:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe prototype\step36_grammar_probe.py
```

Expected final line: `TOTAL: 21 cases; 21 matched; 0 mismatched`.

Using the venv's Python executable avoids PowerShell activation-policy issues.

## B. Run the syntax probe locally (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python prototype/step36_grammar_probe.py
```

Expected final line: `TOTAL: 21 cases; 21 matched; 0 mismatched`.

These checks only reproduce the supplied prototype; they do not test hardware compatibility.

## C. Optional: Initialize version control

```bash
git init
git add .
git commit -m "Freeze Phase 3 language design and verification"
```

Check files before committing. The `.gitignore` excludes local virtual environments and standard generated files.

## D. Use Codex with project files on your PC

Codex CLI can inspect, explain, and—subject to its permissions—edit files in the project directory. It is not the same as running the model entirely offline.

1. Install a recent Node.js/npm release if it is not already available.
2. Install Codex CLI:

   ```bash
   npm install -g @openai/codex@latest
   codex --version
   ```
3. From the **project root**, run `codex` and follow the interactive sign-in instructions (for example, Sign in with ChatGPT if available).
4. Tell Codex to read `AGENTS.md`, `docs/PHASE3_LANGUAGE_INTERFACE.md`, `docs/STEP_3_6_VERIFICATION.md`, and `docs/PHASE4_PROPOSAL.md` before proposing work.
5. Begin in review/plan mode. Inspect any proposed file modifications and check `git diff` after approved tasks.

On Windows, use PowerShell. WSL can be an alternative if your chosen development environment works better there. For an IDE workflow, install the **Codex** extension in VS Code and open the extracted folder. Follow the extension's sign-in prompts.

**Starting prompt:**

> Read AGENTS.md, docs/PHASE3_LANGUAGE_INTERFACE.md, docs/STEP_3_6_VERIFICATION.md, and docs/PHASE4_PROPOSAL.md, and inspect grammar/phase3.ebnf and grammar/phase3.cfg. Explain the current project architecture, identify unresolved implementation choices, and propose a precise Step 4.1 module layout and AST contract. Do not edit source files or frozen specifications. Do not proceed to Step 4.2 without explicit approval. List verification commands and acceptance tests.

Codex should be started in the project root rather than an unrelated directory, so it has relevant local context. Limit its working folder and review requested permissions; do not provide access to unrelated personal files or secrets.

## E. After approving Step 4.1

Implement in small increments: lexer/parser, then AST/resolution, then type/unit checks, then configuration materialization, then constraints, then MongoDB. Keep all frozen domain and grammar changes review-gated.

## Sources for Codex installation/setup

- https://developers.openai.com/codex/cli
- https://developers.openai.com/codex/ide
- https://developers.openai.com/codex/guides/agents-md
- https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex
