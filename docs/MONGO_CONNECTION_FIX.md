# Mongo catalog connection check and local startup fix

**Implemented — awaiting owner review. 2026-11-23.**

## Findings and scope

The local MongoDB Windows service was Running with Automatic startup. Read-only
checks of localhost:27017 succeeded: starter-samples-v1 contains 27 products and
real-hardware-v1 contains 18 products. No database records were changed.

A reproducible startup failure was identified: HARDWARE_DSL_MONGO_URI was absent
from the inspected environment, and the launcher previously did not provide it.
The IDE therefore rejected Mongo catalog requests even with the service running.
Connecting Compass does not configure the IDE process. This explains that failure
mode; it does not prove the cause of every previously intermittent failure.

## Implementation

The standard local launcher supplies mongodb://127.0.0.1:27017 only when
HARDWARE_DSL_MONGO_URI is absent and no HARDWARE_DSL_IDE_CONFIG override is active.
The setting lasts only for the launcher process. Existing custom URI settings,
including an explicitly empty setting, take precedence. Custom configurations and
direct ASGI launches still need their configured environment variables.

Browsing and validation share a bounded snapshot read (3-second server selection,
5-second operation timeout), with diagnostic codes that do not expose credentials
or driver topology. JSON access does not require a Mongo connection. There is no
automatic fallback from Mongo to JSON, no automatic mirror, and no service change.

The new --check-mongo command reads every configured Mongo catalog revision,
prints counts and revisions, and returns a nonzero exit code if any read fails.
It neither starts the HTTP server nor generates a token, and works while the IDE
port is occupied. A managed Mongo alias can appear before its revision is mirrored;
in that case a missing-revision result is expected.

## How to use it

In PowerShell:

```powershell
cd C:\Users\IAN\Documents\ComputerHardwareDSL
.\Start-IDE.cmd --check-mongo
```

Expected for the current built-in catalogs:

```text
starter-mongo: OK, 27 products, revision starter-samples-v1
real-mongo: OK, 18 products, revision real-hardware-v1
```

Stop the old IDE server with Ctrl+C in its own terminal, then start the updated code:

```powershell
.\Start-IDE.cmd
```

Reconnect the browser IDE with the current session token. In Active catalog choose
real-mongo and select real-types for validation; use starter-mongo with starter-types
for synthetic examples. Open Catalog Manager to browse products. If a generated
token changed, update the website server's private DSL_TOKEN and restart its
npm.cmd run dev process as explained in the website guide. Never expose this token
in browser environment variables or committed files.

If a stale explicit environment setting overrides localhost, deliberately remove
it in the terminal used to start the IDE, or set the correct URI for that terminal.
Do not replace a custom remote URI without checking which database you intend to use.

| Code | Meaning and next action |
|---|---|
| IDE_MONGO_NOT_CONFIGURED | Required URI variable is absent or empty; use the standard launcher or configure the custom environment. |
| IDE_MONGO_UNREACHABLE | Server selection/connection failed; run Get-Service MongoDB and verify the intended host and port. |
| IDE_MONGO_ACCESS_FAILED | Server rejected an operation; check database permissions/authentication privately. |
| IDE_MONGO_REVISION_MISSING | Connected, but the requested snapshot does not exist; mirror that published catalog revision through the existing catalog workflow. |
| IDE_MONGO_SNAPSHOT_INVALID | Stored snapshot failed the repository contract; inspect it before repairing or publishing a new revision. |
| IDE_MONGO_DRIVER_UNAVAILABLE | Use the approved project environment containing PyMongo. |
| IDE_RESOURCE_UNAVAILABLE | Other configuration or resource failure; check server-owned configuration. |

If failures recur, record the diagnostic code, chosen catalog, and result of
--check-mongo at the time. Do not send connection strings with credentials.

## Verification

Python 3.11, existing .venv311; no dependencies installed:

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_mongo_connection.py tests/ide/test_browsing.py tests/ide/test_release.py tests/ide/test_validation.py -q
```

Result: **53 passed**, 0 failed, one existing FastAPI/Starlette HTTPX deprecation
warning. The first run found one old generic-diagnostic assertion; it was updated
to the new missing-configuration code and the complete focused run passed.

Live checks: --check-mongo succeeded. Through the real IDE API in TestClient, each
Mongo catalog passed three listing/detail cycles, with snapshot matching and all
listed products equal to the corresponding JSON catalog. No test double was used
for those Mongo reads. This is local integration evidence, not a long-duration
availability test or a fresh browser acceptance run.

Integrity checks passed for all 12 recorded baseline hashes and all 80 source/test
files in the Phase 4 checkpoint. git diff --check passed (line-ending notices only).

## Hardcoded website content and next work

The desktop shown in the screenshot already loads demo-desktop v1 from the
published API. Its synthetic hardware comes from that saved snapshot. The laptop
page still has a hardcoded fixture. Prices, artwork and cart remain website demo
content; they are not derived from DSL hardware validation.

Author the intended computer definitions in the IDE, save their editable projects,
validate, export DSL, and publish immutable versions through the existing API.
Follow [the complete website guide](WEBSITE_MODELS_USER_GUIDE.md). Model publication
currently uses a JSON catalog snapshot; Mongo catalog browsing is a separate concern.
Changing the live catalog does not rewrite an already published model version.

After reviewing this fix, expand the catalog with verified hardware and matching
type/profile data, then author the real computer offerings. Replacing the laptop
fixture requires a website change too. No expansion, fixture replacement, publication,
commit, freeze, or public deployment was performed in this connection-fix task.
