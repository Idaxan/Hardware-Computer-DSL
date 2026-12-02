# Computer Hardware DSL

A Python DSL and local visual IDE for building computer models, choosing catalog hardware, checking declared compatibility rules, and publishing versioned models for a separate website.

This guide covers installation and startup from a source checkout on **Windows**. The IDE's bounded parser currently requires Windows; Python 3.11 is the recommended runtime.

## 1. Requirements

Install these tools before continuing:

- **Git** to clone the repository.
- **Python 3.11** with the Windows Python launcher (`py`). The package supports Python 3.11+; the commands below select 3.11 explicitly.
- A modern browser for the IDE.
- **MongoDB Community Server**, only if you want to use the MongoDB catalog. The JSON catalog works without a MongoDB server.

Node.js and npm are **not required for this IDE**. They are needed only for the separate Jastax website.

Open PowerShell and check:

```powershell
git --version
py -3.11 --version
```

If `py` is unavailable, use the full path to your Python executable when creating the environment.

## 2. Clone the project

Run these commands in the folder where you want to keep the project:

```powershell
git clone https://github.com/Idaxan/Hardware-Computer-DSL.git
cd Hardware-Computer-DSL
```

If you already have a checkout, open PowerShell in that existing project folder instead. Run all remaining commands from the project root, where `pyproject.toml` and `Start-IDE.cmd` are located.

## 3. Create the environment and install requirements

```powershell
py -3.11 -m venv .venv311
.\.venv311\Scripts\python.exe -m pip install -r requirements-dev.txt -r requirements-ide.txt -r requirements-mongo.txt
.\.venv311\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv311\Scripts\python.exe -m pip check
```

These commands install the pinned parser, development/test tools, IDE backend, and MongoDB Python driver, then register this checkout as an editable Python package. Installation requires internet access. Installing the MongoDB driver does **not** install or start a MongoDB server.

Use the environment name **`.venv311`**: the supplied launchers look for that exact folder. You do not need to activate it or change PowerShell's execution policy.

## 4. Start the IDE

Check prerequisites first:

```powershell
.\Start-IDE.cmd --check
```

Then start the server:

```powershell
.\Start-IDE.cmd
```

1. Keep this terminal open.
2. Open [http://127.0.0.1:8765](http://127.0.0.1:8765) in your browser.
3. Copy the **session token** printed in the terminal into the IDE's **Local session token** field.
4. Click **Connect**.

The launcher generates a new token unless `HARDWARE_DSL_IDE_TOKEN` is already configured. If it is configured, use that token. Keep tokens private and reconnect after restarting with a new token.

To stop the server, press **Ctrl+C** in its terminal. Save your project before refreshing or closing the browser.

Equivalent startup command:

```powershell
.\.venv311\Scripts\python.exe -m hardware_dsl_ide
```

The launcher does not start MongoDB, start the separate website, or open a browser automatically. This is a local development service, not a public deployment.

## 5. Load and validate your first desktop

The active catalog is **complete-desktop-v2**, containing 40 products: five each for CPU, motherboard, RAM, SSD, GPU, PSU, chassis, and CPU cooler.

1. Click **Load starter** to open the editable `CompleteDesktop` example.
2. Confirm these settings on Validation:
   - Catalog: **complete-desktop-json**
   - Type profile: **complete-desktop-types**
   - Completion profile: **real-desktop-v1**
   - Mode: **complete**
   - MemoryChoice: **Standard16**
3. Click **Validate computer**. The supplied starter should report **passed** and completion **satisfied**.
4. Make changes in **Computer Builder**, click **Apply & review**, and validate again.

For an example with five choices in every category, use **Open project** to load [desktop-final.hardware-project.json](ide/examples/desktop-final.hardware-project.json). Use the same catalog, type/completion profiles and complete mode as above. Select one option per group using these passing defaults:

| Group | Option |
|---|---|
| ProcessorChoice | Ryzen5_7600 |
| MotherboardChoice | B650M_Pro |
| MemoryChoice | DDR5_5600_16GiB |
| StorageChoice | Samsung990_1TB |
| GraphicsChoice | RTX4060_8GiB |
| PowerSupplyChoice | RM750e |
| CaseChoice | PopAir |
| CoolerChoice | NH_U12S_Redux |

Then click **Validate computer**. Some combinations intentionally fail fit checks: `PopMiniAir` with `B650_Tomahawk` fails motherboard fit, and `PopMiniAir` with `RM650` fails PSU length. The [validation request JSON](ide/examples/desktop-final.validate-request.json) also contains the full default API request; it is not an editable IDE project.

| Action | Purpose |
|---|---|
| **Save project** | Download editable project JSON; reopen with **Open project**. |
| **Download DSL** | Download the generated language; apply pending draft changes first. |
| **Validate & publish** | Save a versioned model through the backend for website integration. |

Project JSON preserves editable components, options and rules, but does not save active selections, validation settings or session tokens. Downloading a file does not publish a model.

## 6. Optional: use the local MongoDB catalog

Start your installed MongoDB server at `127.0.0.1:27017`. If you installed it as a Windows service, ensure that service is running.

Copy the supplied JSON catalog into local MongoDB:

```powershell
.\.venv311\Scripts\python.exe scripts\seed_complete_desktop_mongo.py
.\Start-IDE.cmd --check-mongo
```

Expected check result:

```text
complete-desktop-mongo: OK, 40 products, revision complete-desktop-v2
```

The import targets database `hardware_dsl`, collection `catalog_snapshots`, revision `complete-desktop-v2`. Running it again verifies the existing snapshot; it does not overwrite a different revision's contents. The seed script explicitly targets local MongoDB.

In the IDE, choose **complete-desktop-mongo** to browse and validate against that snapshot. Use the same type and completion profiles as the JSON catalog. JSON and MongoDB are snapshots, not continuously synchronized copies.

Publication currently requires **complete-desktop-json**. Switch back to JSON before validating and publishing. Click **Validate & publish**, choose a model ID and unused version, then **Confirm & publish version**. Existing published versions are not overwritten.

## 7. Run checks

Quick example verification:

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/ide/test_desktop_final_example.py -q
```

Full automated suite:

```powershell
.\.venv311\Scripts\python.exe -m pytest -q
```

Some tests require additional runtime facilities or explicit opt-in, such as live MongoDB. Read pytest's reported skips; a skipped live test does not verify your database connection. Node.js is needed for tests that execute the browser's JavaScript modules, but not for normal IDE startup.

The historical grammar reference can also be run separately:

```powershell
.\.venv311\Scripts\python.exe prototype\step36_grammar_probe.py
```

Its expected result is `TOTAL: 21 cases; 21 matched; 0 mismatched`. It is a historical syntax probe, not a substitute for production tests.

## Troubleshooting

| Problem | What to do |
|---|---|
| PowerShell says scripts are disabled | Use `.\Start-IDE.cmd`, not `.\Start-IDE.ps1`. No policy change is needed. |
| `.venv311` is missing | Complete step 3 from the project root. |
| A Python module is missing | Install all three requirements files, then the editable package, using the same `.venv311` interpreter. |
| Port 8765 is already in use | Use the running IDE, or stop its terminal with Ctrl+C before restarting. |
| Unauthorized API request | Connect with the current backend token; generated tokens change after a restart. |
| MongoDB does not connect | Check that its server is running, run the seed command, then `--check-mongo`. Use JSON while MongoDB is unavailable. |
| Complete validation reports a missing profile | Select `real-desktop-v1` as the completion profile. |
| The separate website reports Failed to fetch | Start the DSL backend and configure the website server's address, token, model ID and published version. The separate website checkout is not included in this repository. |

## Source locations

The submission keeps this README as its documentation. Detailed guides, approval records, reference PDFs and other Markdown documents are excluded from tracking and remain in the owner's local workspace. Earlier Git commits still contain previously tracked documentation.

| Path | Purpose |
|---|---|
| `grammar/phase3.ebnf` and `grammar/phase3.cfg` | Approved, frozen language grammar specifications |
| `src/hardware_dsl/parser/` | Production parser and executable Lark grammar |
| `src/hardware_dsl/` | AST, catalogs, resolution, types, configurations, constraints and CLI |
| `src/hardware_dsl_ide/` | Local backend and API |
| `ide/frontend/` | Visual IDE |
| `ide/examples/` | Editable JSON projects and DSL examples |
| `data/complete_desktop_v2/` | Current catalog, type profile, completion profile and product sources |
| `data/published_models/` | Local versioned publication snapshots |
| `tests/` | Automated tests |

Phase 2, Phase 3 and Step 4.1 remain frozen. This submission cleanup does not change the approved language or implementation contracts. Validation covers the supplied profiles and declared rules, not every possible physical or commercial requirement.
