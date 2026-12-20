# Repository hygiene

Commit application code, test code, dependency pins, documentation, required test fixtures and source provenance. File extensions alone do not determine whether something is disposable: configuration and fixtures may require JSON, while performance-result JSON is generated output.

Keep current Markdown guidance listed in [the documentation index](README.md), plus the root development instructions. Superseded documentation, legacy implementations and one-time migration scripts are preserved in [one verified history archive](../archive/README.md). Add future routine output to `.artifacts/`, not new dated documentation folders. Source datasets, active application state and selected thesis evidence are necessary project assets even though they are not application code.

Routine browser screenshots now go to `.artifacts/browser-monthly/`. Performance screenshots go to `.artifacts/performance/`. These directories are ignored by Git and Docker and reuse stable filenames. The performance test prints measurements by default; saving JSON is optional:

```powershell
.venv\Scripts\python.exe tests/browser_monthly_performance.py .artifacts/performance/results.json
```

Historical `evidence/` files referenced by research documentation remain tracked. Do not delete all evidence, all JSON, or all images. Keep only deliberately selected evidence for a release or thesis milestone; routine reruns belong in `.artifacts/`.

Preview safe cleanup, then apply it:

```powershell
powershell -NoProfile -File tools/clean_generated.ps1
powershell -NoProfile -File tools/clean_generated.ps1 -Apply
```

The cleaner checks paths, refuses tracked files and linked directories, and removes only known test scratch folders, Python caches in source/test/tool directories and pytest caches. It preserves `.artifacts/`: this directory now contains private migration backups, release checkouts and deployment evidence as well as disposable output. Review individual artifact directories before any separate cleanup; Git exclusion does not mean they are safe to delete. It also preserves `.monthly/` (active data and accounts), `.venv/`, `.git/`, source datasets, model/job state, archives and historical evidence. Stop test runs before cleaning their temporary output. If Windows denies access, retry with the permissions used to create those test folders; do not reset permissions across the repository.

Review `git diff --cached --name-only` before committing. `.gitignore` prevents new files from being added by default; it does not untrack files already committed or shrink Git history. Removing old committed binaries from history is a separate coordinated task, not routine cleanup. Never use an unrestricted `git clean -fdx`: it can delete the environment, local database and secrets.

## Interpreting dated review evidence

At the time of this review, source commit `dc5d719` contained 323 tracked files, before this cleanup branch. The 17 December runtime release is `cdc6e14`; see [current release status](README.md). File counts, release comparisons and test results in the dated review below describe 7 December only and do not certify the current checkout.

## Repository review - 7 December 2026

The working tree contains 298 tracked files, about 48 MiB of file contents (excluding Git history and ignored local files). All tracked files are present. Most size comes from research evidence, reports and reconciliation material; it is not the deployable application size. The 48 runtime/configuration files in the latest Render release manifest match this working tree. The history archive passes its CRC check and all 288 manifest hashes. No files were deleted or moved during this review.

| Files or directory | Purpose and retention |
|---|---|
| `app.py`, `dashboard/` | Current application, shared interface assets, persistence, forecasting and worker code. Keep in Git and the runtime package. |
| `requirements*.txt`, `pyproject.toml` | Runtime/development dependencies and package/test configuration. Keep; dependencies remain unchanged. |
| `Dockerfile`, `.dockerignore`, `render.yaml`, `Procfile`, `run.bat` | Container, hosted and local entry points. Keep; each supports a documented launch path. |
| `deploy/` | Deployment templates, private setup helper and local cloud-worker launcher. Keep scripts and `.env.example`; exclude real `.env` files. Retain the prepared future-hosting templates. |
| `tests/`, `tools/` | Regression checks, packaging, migration, timing and maintenance tools. Keep maintained source; exclude caches and generated results. |
| Root guidance, `docs/` | Setup, architecture, methodology decisions, deployment records and selected thesis evidence. Keep current guidance and clearly dated historical evidence. |
| Root source CSV/XLSX, `archive/`, `evidence/`, `reconciliation/` | Source provenance and historical research/verification material. Preserve; excluded from deployment. Older algorithms and duplicate captures here are historical records, not current runtime modules. Consolidation would require a separate reference/recovery review. |
| `.github/`, `.cursor/`, `.vscode/`, `AGENTS.md`, `CLAUDE.md` | Optional repository maintenance, editor and assistant configuration. Not runtime requirements, but intentionally tracked development support; no need to resend unchanged files. |
| `.monthly/`, `.forecast-jobs/`, `.weekly-models/` | Local accounts, datasets, saved results and job/model state. Preserve locally; excluded from Git and deployment. |
| `.artifacts/` | Mixed local outputs, private backups and release checkouts. Excluded from Git and deployment; preserve and review individually. The cleaner now leaves this directory untouched. |
| `.venv/`, `.browser-tools/` | Local development/browser tooling. Keep for this installation; excluded from Git and deployment. Reinstallation is unnecessary. |
| `__pycache__/`, `.pytest_cache/`, `*.egg-info/`, `debug.log` | Generated cache, install metadata and log output. Not source; excluded from Git. Regenerable, but deletion is unnecessary for a clean push. |
| Root `assets/` | Empty legacy directory in this workspace; current assets are under `dashboard/assets/`. Not tracked or deployed. No runtime dependency found. |
| `.git/` | Repository history and local branch/index state. Preserve; never deploy. |

The reviewed change list is recorded in ignored `.artifacts/repository-review-20261207/push-files.txt`: 22 files covering runtime fixes, regression tests, timing/cleanup tools and current documentation. Runtime-only publication already contains the application fixes; the full source branch still needs the tests and documentation. No new datasets, screenshots, reports, release ZIPs, credentials or local databases belong in this change set. A read-only GitHub check confirmed the source branch is one commit ahead of remote `b39fa3d`: existing local commit `95d70dc` contains the earlier deployment preparation. Review that commit when publishing, since pushing a branch sends commits, not just the newly selected files.

The audit confirmed that private environment/state paths are ignored and found no exact saved database-URL/signing-key values in tracked or nonignored new files. This is a scoped working-tree check, not certification of the entire Git history. Windows denied traversal of several old test-output folders under `evidence/`; their contents were not classified or removed. Inventory and verification results remain under `.artifacts/repository-review-20261207/`.

Fresh verification for this review: **136 pytest tests passed, 11 cloud-only cases skipped**, with seven existing Dash DataTable deprecation warnings. Cloud connection variables were removed for these local runs. The initial sandboxed run encountered temporary-folder permission errors; the isolated rerun outside that restriction passed. Cleanup regression tests use a synthetic repository and confirm recovery/release-file preservation and refusal to delete tracked files. Pyflakes, 44 relative documentation link targets and `git diff --check` passed.

The first full browser run timed out at the final viewer download check. A focused mobile viewer check downloaded HTML, JSON and CSV successfully; an unchanged full browser retry then passed real synthetic forecasting, mobile layouts, role checks and exports with no browser errors. The intermittent first timeout is not attributed to a proven cause and no export code was changed. Both runs are retained as `browser-verified.log` and `browser-rerun.log`; pytest evidence is `pytest-verified.log` in the review artifact directory. No new hosted timing or cloud integration acceptance is claimed by this review. Nothing was staged, committed, pushed or deployed.
