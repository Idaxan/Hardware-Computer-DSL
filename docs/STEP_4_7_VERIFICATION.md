# Step 4.7 verification

**Status: COMPLETE AND APPROVED. Date: 2026-11-18.**

| Runtime | Scope | Result |
|---|---|---|
| Python 3.11.9 | Initial `pytest tests/catalog tests/validation -q`, URI unset | 69 passed, 1 skipped in 0.71 s |
| Python 3.15.2 | Initial local adapter tests | 26 passed in 0.29 s |
| Python 3.11.9 | Live test alone, localhost socket access enabled | 1 passed in 0.61 s |
| Python 3.15.2 | Final local adapter and live tests together | 27 passed in 2.41 s |

There are 26 new local cases plus one live case. The Python 3.11 affected run includes
43 unchanged catalog/resolution cases. No full-suite or resource benchmark rerun was
needed. Historical grammar prototype and prior tests are unchanged.

After approved dependency installation, an intermediate Python 3.11 affected run
reported 69 passed and 1 failed in 14.00 s: the sandbox denied the localhost socket
(WinError 10013). The same live test then passed with network permission enabled;
no implementation changes were needed. The final Python 3.15 live run also passed.
This was an execution-environment failure, not a claimed successful initial run.

Environment: existing local MongoDB 9.0.8 at localhost:27017; PyMongo 4.20.0 and
dnspython 2.9.2 installed only in .venv311 and .venv. No new server, container or
interpreter was installed. Optional dependencies are recorded in requirements-mongo.txt
and the mongo package extra. No credentials were recorded.

Local checks cover lookup/resolution parity, exact decimals/large integers, deep
immutability, export fidelity, isolated loaded snapshots, invalid content/envelopes,
revision/UTF-8 limits, acknowledged writes and infrastructure error propagation.
The live test imports into a UUID-named temporary collection, reloads using a second
client, exercises the shared contract and exact export, confirms DuplicateKeyError,
and drops only its temporary collection. This verifies real driver/server behavior,
not just a collection double. Unrelated user collections were not modified.

Integrity checks compare all 12 frozen hashes in STEP_4_2_VERIFICATION.md and all
73 prior source/test/fixture files against step_4_6_review.zip. Frozen Step 4.1
documentation is compared against its original archive. The review ZIP contains a
SHA-256 manifest and excludes environments, caches, credentials and Git metadata.

Limits: one local server version, no authentication/failover/Atlas deployment matrix,
no hard memory guarantee. No Step 4.8 work, commit or separate freeze action occurred.
