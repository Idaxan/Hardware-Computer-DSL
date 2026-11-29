# IDE Step 13 — local usability and release verification

**IMPLEMENTATION AUTHORIZED. 2026-11-21.**

Provide one local startup command with preflight checks and clear instructions.
Use the existing Python 3.11 environment; never auto-install packages or interpreters.
Generate a fresh in-memory session token when none is configured, display it only
in the user's startup terminal, and preserve existing configured tokens. Keep
loopback binding, authentication, request limits and access-log suppression.

Add a read-only --check mode. Detect missing source-checkout assets/dependencies,
invalid configuration/token and an occupied port without stopping any process.
Document that the IDE currently runs from the source checkout, not a standalone
wheel/installer. Do not change frozen packaging or engine contracts to imply otherwise.

Add one integration journey from edited catalog publication to picker conversion,
project save/open, production bounded parsing and Python validation. Reuse existing
tests for rules/configurations rather than duplicating the engine suite. Verify
protected integrity and prepare a local review archive and consolidated user guide.

Browser rendering and real Mongo mirroring remain separate acceptance items unless
actually exercised. Label the result a local review candidate, not a certified/public
release. No deployment, commit, freeze, dependency installation or next phase.

## Startup follow-up (2026-11-21)

Provide Start-IDE.cmd as the recommended Windows entry point after the owner
reported PowerShell script execution being disabled. Invoke the same Python module,
forward arguments, preserve the exit code and restore the calling directory. Do not
change execution policy, install software or alter backend contracts.
