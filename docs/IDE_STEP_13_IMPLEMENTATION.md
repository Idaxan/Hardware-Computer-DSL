# IDE Step 13 — local usability/release candidate

**IMPLEMENTED — AWAITING OWNER REVIEW. 2026-11-21.**

Added Start-IDE.ps1, which invokes the existing Python 3.11 environment from the
correct project directory. The existing module runner now has --check, basic
runtime/dependency/checkout/configuration/token checks, an occupied-port check,
clear startup instructions and a fresh process-only session token when unset.
Configured tokens are preserved and their values are not printed. Binding remains
127.0.0.1:8765, single worker, authenticated API, access logging disabled. No process
is killed by the launcher and no dependency, database or browser is auto-started.

The consolidated [IDE user guide](IDE_USER_GUIDE.md) covers startup, fixed hardware,
configuration choices, guided rules, catalog management, saves/backups, troubleshooting
and current limits. Historical step documents remain available as implementation
records; the consolidated guide is the current entry point.

Added focused launcher tests and a catalog publication → search → actual JavaScript
picker → project save/reopen → production bounded parse → semantic validation
integration case. Existing configuration/rules/editor cases supply the rest of the
regression coverage. See [verification](IDE_STEP_13_VERIFICATION.md).

This is a local review candidate, not an installer, public deployment, standalone
wheel, frozen release or proof of complete hardware compatibility. Full browser
acceptance and a live run of the new catalog-mirror endpoint remain explicit review
items. Source-checkout packaging is unchanged. Step 13 does not silently close
historical browser verification limitations.

Changed files: src/hardware_dsl_ide/__main__.py, Start-IDE.ps1,
tests/ide/test_release.py, the consolidated guide, Step 12 approval, Step 13
design/implementation/verification, README/index/status documents and review ZIP.
No frozen engine/specification changes, new dependencies, commits, push or freeze.
No subsequent step is authorized.

## Startup follow-up (2026-11-21)

Added Start-IDE.cmd and made it the recommended command in README and the user guide.
It locates the existing environment relative to the script, runs from the checkout,
forwards --check and other module arguments, restores the calling directory and
returns the module exit code. Missing environments produce a readable error.
The PowerShell launcher and direct Python command remain available. No execution
policy or browser preference is changed. Browser acceptance and live Mongo mirroring
remain pending; no visual redesign or drag-and-drop milestone was started.
