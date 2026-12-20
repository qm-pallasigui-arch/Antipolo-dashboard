# Current documentation

**Current release status — 17 December 2026:** runtime commit `cdc6e14` on `deploy/render-free-20261202` contains the post-grading interface changes; the source commit at the time of this review was `dc5d719` on `improve/UI`. Maintain the published provisional website while completing the outstanding research approvals and acceptance checks. The dated entries below describe their own handoffs and do not override this release status.

**14 December 2026 — Track B selected for preparation:** the [frozen specification and approval record](../THESIS_READINESS.md#track-b-selected-specification-and-preparation--14-december-2026) records the owner's selection of v1, reproducible partition preparation and 714 unexecuted candidate outcomes. Researcher/adviser approval metadata remains pending. The active forecasting algorithm, source data and deployment remain unchanged.

**13 December 2026 — post-grading work:** the [current reconciliation and readiness matrix](../THESIS_READINESS.md#post-grading-reconciliation--13-december-2026) supersedes older phase summaries for this sprint. Official grades remain frontend 20/40 and backend 31/60. Local changes and fresh verification are separate from the deployed release. Supabase staging acceptance and MFA key/recovery preparation remain open; no commit, push or deployment was made under this handoff.

- [Setup and behavior](../README.md)
- [Architecture](../ARCHITECTURE.md)
- [Chapter 3 reconciliation and methodology readiness](../THESIS_READINESS.md)
- [Chapter 3 manuscript-versus-code reconciliation, Table 9 audit and remaining approvals](../THESIS_READINESS.md#chapter-3-decision-report-for-researcheradviser-approval) — reconciled against the owner-supplied `BRPM_Chapter1-5.pdf`; supersedes the capture-only ten-pending interpretation.
- [Data dictionary](MONTHLY_DATA_DICTIONARY.md)
- [UI components](MONTHLY_UI_COMPONENTS.md)
- [Supabase migration plan](SUPABASE_MIGRATION.md)
- [Repository hygiene and cleanup](REPOSITORY_HYGIENE.md)
- [Thesis audit, evidence and listing tools](thesis-program-listings/README.md)
- [Historical archive and recovery instructions](../archive/README.md)

These documents cover the current seven-candidate Prophet + XGBoost prototype. The supplied Chapter 3 finalization capture leaves ten analytical choices open; the reconciliation above distinguishes them from settled source semantics, model family, twelve-month horizon and MAE/RMSE/MASE metrics. Superseded handoffs, old documentation trees and legacy implementations are compressed into one archive rather than mixed with current guidance.

## Historical deployment plans and records (1–9 December 2026)

**Deployment plan and record:** publish the provisional website on Render Free, keep persistence in Supabase Free, and run the forecast worker on the owner's computer. On 1 December, 313 rows across 14 tables were copied and verified, preserving local data and backups; all 18 cloud acceptance tests passed. The restricted runtime credential is saved privately and verified. AWS hosting is deferred to preserve credits; retain the prepared Sydney configuration for the later move. Supabase is verified on Free: **Antipolo-dashboard** is the organization, and project `vhmxfxbodhqrbaeumlxi` is in Tokyo. The runtime-only release was published to GitHub on 2 December and Render access is verified. My Workspace is confirmed and the Free service is live at [antipolo-dashboard-v3fv.onrender.com](https://antipolo-dashboard-v3fv.onrender.com). The owner corrected the private settings from Secret Files to Environment Variables. The startup preflight confirms database connectivity. On 3 December, public health/login/CSS returned 200 and anonymous dashboard access redirected to login. Request-scoped PostgreSQL connection reuse is deployed. On 4 December, browser navigation was also deployed with two server callbacks per tab instead of seven; headings update locally while data remains server-authorized. Full browser regression and public health/access checks pass; subsequent administrator timing is recorded below, while viewer timing remains open. The verification is recorded in the runbook. The reported 500 MB build limit came from Vercel; use the prepared Render Docker service. High guidance is the saved deployment preference. Follow [the first-release runbook](SUPABASE_MIGRATION.md); remaining Chapter 3 methodology work follows the provisional launch instead of blocking it. Keep prototype labeling before claiming a successful release.

**Release record, 9 December at 21:28 Philippine time:** single-column page sections, the Notifications layout fix and graph-first Forecasting are live on Render Free (commit `4df85e1`). Automatic deployment and Blueprint syncing are enabled for pushes to `deploy/render-free-20261202`. Startup database connectivity, 11 public HTTP checks and desktop/mobile login rendering passed; 22 packaging tests passed. Authenticated hosted navigation remains unverified for this release. Only runtime files were published; source tests and documentation remain local. See [release verification and publishing behavior](SUPABASE_MIGRATION.md#single-column-release-and-automatic-deployment---9-december-2026).

**Phase 1 performance, 7 December:** the latest administrator rerun passed all 24 transitions and account-page access with no recorded navigation errors. Data & Quality median content readiness fell from 5.256 to 3.632 seconds (30.9% lower in these samples); Notifications is now 3.665 seconds versus the original 6.333-second baseline. Other page timings are mixed, with Dashboard at 5.072 seconds, so Phase 1 remains open. These small samples use normal polling and different test times, not a controlled load comparison. See [the latest results and diagnostic limits](SUPABASE_MIGRATION.md#phase-1-continuation---7-december-2026).

Both batching optimizations are live on Render Free. Coverage batching passed 59 relevant tests, full browser regression and read-only synthetic PostgreSQL verification on 6 December; those tests were not rerun merely to update documentation on 7 December. The 7 December helper retry succeeded after an initial preparation failure; the helper now reports safe failure stages. Shared connection/transaction overhead is the next candidate: a local-to-Supabase read-only profile measured about 0.4 seconds connection setup, but Render-side attribution remains unverified. The owner deferred adding a Psycopg pool and requested unchanged dependencies. Instead, state polling now batches four reads into one query/transaction; 51 relevant tests, read-only PostgreSQL checks and the focused browser polling regression passed. This dependency-free runtime change is live on Render; the database startup probe and all five public health/access checks passed. Authenticated hosted timing for this release remains pending, so no hosted speedup is claimed for it yet. Hosted viewer timing remains pending because no viewer login is available.

The root `AGENTS.md` and `CLAUDE.md` contain development-assistant instructions. They are not application dependencies, but should remain available to the tools used on this project.

## Broader follow-up sprints

These four roadmap items are separate from the numbered UI layout phases. Layout Phases 4 and 5 were subsequently implemented in this session; see the completion record in the UI document for verification and remaining limitations. See the reconciliation below before treating this table as the complete remaining-work list.

The forecast reliability sprint adds batch locking, persisted progress, interruption recovery, partial-failure feedback, explicit forecast dates and labels for earlier rankings. Model settings and source-data semantics are unchanged. The thesis package remains historical verification evidence; its source hashes and test counts do not certify later code changes.

| Priority | Sprint | Scope and acceptance checks |
|---|---|---|
| 1 | Accessibility and interaction | Implemented targeted focus, progress-announcement stability, control contrast and long-error fixes on November 16; 69 tests and the full browser regression pass. Manual screen-reader acceptance and exhaustive traversal remain open; see the UI sprint record. |
| 2 | Durable forecast execution | Implemented November 16: database queue, separate supervised model process, confirmed cancellation, retained batch history and local/container launch wiring. Local lifecycle and browser verification pass; Linux container and PostgreSQL acceptance carry into Sprint 3. |
| 3 | Performance and deployment | Idle polling adaptation and local load measurements implemented November 29; dedicated PostgreSQL queue contracts prepared. Supabase/AWS execution, restart/recovery and staging backup/restore acceptance are deferred while cloud environments are unavailable. No separate Linux setup workstream. |
| 4 | Research handoff | Chapter 3 capture reconciled November 29; its synchronous-web execution note is outdated and ten analytical choices remain open. Obtain explicit approval before implementing final methodology; regenerate source listings and evidence after stabilization. |

These are proposed follow-up sprints, not authorization to change methodology, add dependencies or deploy.

## Agent handoff reconciliation — 15 November 2026

This summary reconciles the current working tree, the [UI phase record](MONTHLY_UI_COMPONENTS.md), the roadmap above and [methodology readiness](../THESIS_READINESS.md). It supersedes interpreting the four roadmap items as the only remaining phases. The initial handoff changed documentation only. The subsequent owner request authorized finishing the layout phases first; the status rows below reflect that follow-up, while the initial audit evidence remains historical.

### Current project structure and behavior

| Area | Current location and responsibility |
|---|---|
| Startup | `app.py`, `dashboard/app_instance.py`, `dashboard/config.py`, `dashboard/logging_config.py`; Flask/Dash installation and `/healthz`. |
| Interface | `dashboard/monthly/ui.py`, `views.py`, `components.py`, `charts.py`, `navigation.py`; shared styles and behavior in `dashboard/assets/monthly.css` and `monthly-ui.js`. |
| Data and accounts | `domain.py`, `data_quality.py`, `store.py`, `security.py`, `admin.py`; canonical validation, explicit activation, persistence and server-side permissions. Paths in this row are under `dashboard/monthly/`. |
| Forecasting | `dashboard/monthly/forecasting/` contains configuration, adapter, Prophet, residual features/XGBoost, hybrid composition and evaluation. `services/` orchestrates forecasting and rankings; `repositories/` persists results and coordinates batches. |
| Reports | `dashboard/monthly/reports.py`; HTML, JSON and CSV exports are already implemented. |
| Verification | `tests/` contains unit/integration tests and browser/performance scripts; `tools/verify_prototype.py` exercises real models in an isolated database. |
| Documentation and provenance | Current guidance in root Markdown and `docs/`; historical thesis evidence in `docs/thesis-program-listings/`; verified history ZIP and original tuning-script provenance in `archive/`. |
| Local state and generated output | `.monthly/` is active state, not a test fixture. `.artifacts/` holds routine outputs. Root CSV/XLSX sources, historical `evidence/`, `reconciliation/`, `.forecast-jobs/` and `.weekly-models/` are not permission to delete or reactivate legacy code. |

The operational pipeline remains the provisional monthly Prophet + XGBoost workflow for all seven ICD-10 blocks. Explicit zeros, unknown values and actual reporting dates must remain intact. Historical Top Five and projected rankings are separate. Final methodology is not implemented merely by setting prototype mode to false.

### Reconciled phase status

The UI document contains an earlier November 8 review sequence and a later **Layout overhaul** sequence; their repeated phase numbers are not interchangeable.

| Workstream | Established status | Next work / boundary |
|---|---|---|
| Layout Phase 1 | Implemented in the recorded November 9 work: shared shell/navigation and Dashboard layout. | Manual accessibility checks remain; this is not a claim of full accessibility conformance. |
| Layout Phase 2 | Implemented in the recorded November 14 work: Disease Trends and Forecasting layouts. | Preserve real progress, table alternatives and responsive chart behavior. |
| Layout Phase 3 | Implemented in the recorded November 14 work: Model Performance and Data & Quality layouts. | Preserve persistent upload controls, viewer coverage and shared chart configuration. |
| Layout Phase 4 | Implemented November 15 after this initial handoff. | Reports retain three responsive export cards; Notifications use persistent 3/9 filters/activity with fit-aware sticky behavior; Help uses 8/4 content/glossary. See the UI completion record. |
| Layout Phase 5 | Implemented November 15 after owner clarification. | Responsive account creation/management panels, associated password-reset disclosures, visible feedback and server-enforced self-demotion/self-disable protection. Forced-first-login password changes remain outside scope. |
| Forecast reliability / durable execution | Batch locking, persisted progress, heartbeats, interruption recovery and late-write protection now support the dedicated worker. The web callback queues through `service.submit`. | Local tests cover stopping process trees, cancellation, refresh, history and real models; PostgreSQL/container operational checks remain Sprint 3. |
| Four broader roadmap sprints | Still documented follow-up work, with some foundations already implemented. | Accessibility completion; durable execution; performance/deployment; research handoff. They are not numbered layout Phases 4–7 or four wholly untouched features. |

Phase 4 acceptance is already recorded in the UI document: before/after captures at 1920, 1440, 1024, 768 and 375px; no page overflow or obstructive sticky controls; keyboard/filter/disclosure checks; notification empty/unread states and mark-read confirmation/cancel; all three exports for both roles; Help links/glossary; relevant pytest and full browser regression. Reuse the established requirements unless scope changes.

### Remaining implementation and decision gaps

- **Durable jobs:** implemented by the November 16 continuation below. The supervisor stops model descendants, and new batch history is retained separately from the current slot. Previously overwritten legacy batch records cannot be reconstructed. Interrupted work requires an explicit rerun; no partial batch is silently resumed.
- **Polling and cloud:** `ui.py` now uses ten-second idle batch polling and two-second active polling; the separate thirty-second state interval is unchanged. Local polling measurements and adaptation were implemented November 29. PostgreSQL concurrency/recovery, container execution, backup/restore, migration and AWS deployment remain unverified. The opt-in Supabase persistence test does not by itself cover all concurrency/recovery acceptance criteria.
- **Accessibility:** November 16 checks add navigation-heading focus, stable progress notices across timer updates, nine chart/control/notice contrast measurements and long mobile error wrapping. Manual screen-reader behavior, exhaustive keyboard traversal and physical-device/cross-browser checks remain open. This is not full accessibility certification.
- **Security reconciliation:** the owner explicitly authorized fixing self-demotion/self-disable with Phase 5. The server now rejects these self-account changes even with another administrator; other administrators retain existing account-management permissions. Forced-first-login password change remains unsupported and outside this scope.
- **Earlier partial UI items:** original screenshot/run identification (F1), comprehensive advanced-diagnostic wording review (X2), and historical notifications without run references (N1) remain documented limitations. Do not invent a source run or backfill guessed group membership.
- **Research:** The [Chapter 3 reconciliation](../THESIS_READINESS.md) lists all ten pending approvals, including treatment of unavailable evaluation. Source null/zero/date semantics, model family, horizon and MAE/RMSE/MASE metric names are established. Modeling gaps, residual construction/features, configuration/tuning, correction rules, evaluation windows, MASE scaling and uncertainty remain provisional. Do not change these while cleaning up code or layouts.
- **Unused-code candidates:** alternate `fit_predict` functions in both model modules and `ForecastService.generate_forecast` have no repository callers found in the preceding audit. `validate_error_rows` is test-only, not an active training safeguard. `Store.latest_forecast` retains an explicit archive-access test contract. Review compatibility before removal; decorated routes/callbacks are not dead code.

### Evidence reconciliation and immediate checks

The preceding audit in this conversation, dated November 15, ran **62 passing tests, 2 failing tests and 1 skipped Supabase test**. Those were the initial audit results. The subsequent Phase 4?5 implementation reran the full suite: 68 passed, 1 skipped; see the UI completion record. The failures are `test_failed_latest_attempt_is_visible_in_pages_and_reports` (expects a raw status code now translated for display) and `test_counts_are_readable_without_rounding_small_errors_to_zero` (expects `663.0`, while documented whole-count display returns `663`). Reconcile assertions with the documented presentation contract without weakening latest-failure visibility or small-error precision checks.

That audit also recorded clean Pyflakes/dependency checks, browser acceptance PASS, and real synthetic model evidence: seven candidates attempted, two completed, five expected empty-history failures, 24 stored values and an unavailable Top Five. Browser/model PowerShell redirection returned exit 1 despite success output; the browser PASS message and independently checked saved model JSON were the evidence, not a claimed clean shell exit. Initial sandbox attempts had temporary-folder permission failures. See the local [audit summary](../.artifacts/codebase-audit/summary.md), [browser log](../.artifacts/codebase-audit/browser-verified.log) and [model evidence](../.artifacts/codebase-audit/prototype.json); ignored artifacts may not accompany a clone.

Fresh checks for this handoff compared the thesis manifest with current source: **10 of 21 distinct listed source files have different SHA-256 hashes**. The manifest records October 30 and HEAD `ef1431c8`; this checkout is at `545bdbe` with uncommitted work. The generated thesis listing document is absent as documented. The old 51-pass result and canonical seven-success/84-value run are historical evidence, not verification of today's source. Regenerate listings together with fresh verification after implementation stabilizes.

At inspection, Git showed 27 modified tracked files, 189 deleted tracked paths, no staged changes, and untracked instructions, the history ZIP, `batch_repository.py` and `test_forecast_batches.py`. Preserve this working tree. A checkout of HEAD alone will not reproduce it. The preceding audit verified all 288 history-ZIP manifest hashes; do not restore archived code into runtime or treat the loose-file deletions as authorization for further cleanup.

Continuation update: the two presentation assertions were reconciled with documented behavior, and layout Phases 4?5 were implemented after owner clarification. Read the UI completion record for the final verification results. Broader roadmap work and methodology approvals remain separate and were not started. This order is a handoff recommendation, not a newly approved schedule. Before changes, read root `AGENTS.md`, `README.md`, this index and the relevant UI/architecture guidance. Use the existing environment and isolated databases, preserve source data and local state, and do not stage, commit, push or deploy without instruction.

### Current continuation / next-agent handoff - 16 November 2026

The preceding continuation paragraph records the layout-phase stopping point. The owner subsequently requested the accessibility sprint, then "finish next sprint, prepare next." Sprint 1's automated fixes are implemented, with manual screen-reader acceptance still open. Sprint 2's durable execution is implemented and locally verified. No methodology changes or dependencies were added.

Current execution: `ForecastService.submit` persists a queued request and returns; `dashboard.monthly.worker` supervises a separate model process. `process_tree.py` contains descendants, and `runtime.py` wires local/container lifecycle. The current batch slot still coordinates ownership; `forecast_batch_history` retains every new attempt. Cancellation is administrator-only and tied to the batch shown when the confirmation opens. Completed forecasts are retained, remaining writes are fenced, and ranking publication/terminal status are atomic. `run_all` remains synchronous only for worker/tool use. Plain Gunicorn needs its separate worker; `app.py`/`run.bat` and the Docker runtime launch it automatically.

Fresh evidence is in `.artifacts/durable-sprint/`: the full suite passed **81 tests, 1 skipped** (`pytest-acceptance.log`), then the final lifecycle suite passed **20 tests** (`lifecycle-final.log`), including the additional abrupt-supervisor-loss test and final worker query change. The browser regression covers real model execution, cancellation dismissal/acceptance, rerun, refresh/second-tab progress, completed output, roles and five-width layouts. Local startup checked `/healthz` on port 8050 with an isolated database and verified automatic worker exit after the web launcher stopped. See the UI record for final browser evidence and limitations. These are fresh results, not the historical thesis evidence.

**Next: Sprint 3, Performance and deployment.** Follow the ordered acceptance checklist in [Supabase/AWS guidance](SUPABASE_MIGRATION.md): measure browser/worker polling, adapt idle polling, test PostgreSQL concurrency/recovery, verify Linux container signals/process cleanup, then stage a backup/restore drill. Docker is not available in the current shell and no dedicated PostgreSQL test URL was used. Prepare or request those environments when needed; do not treat local SQLite tests as cloud acceptance. No deployment, production migration, commit or push was performed.

Carry forward the manual screen-reader check, research-methodology approvals and existing provenance limitations. Keep explanations concise unless the owner asks for detail.

### Sprint 3 continuation - 29 November 2026

Local polling work is implemented and verified. Batch polling slows to ten seconds when idle and returns to two seconds while queued/running/cancelling. Local action completion, cancellation feedback and navigation refresh progress immediately; unchanged notices preserve focus and terminal timers stop updating. The thirty-second general state interval and worker supervision cadence remain unchanged.

Fresh verification: **88 pytest tests passed, 7 PostgreSQL cases skipped**, with seven existing Dash DataTable deprecation warnings. The full `tests/browser_monthly.py` regression passed with real synthetic forecasts and no browser errors. The updated performance browser check passed: two idle requests in 22.01 seconds, three active requests in 6.5 seconds, and another session's submission discovered in 7.048 seconds. It also checked cancellation, return to idle cadence and retained disclosure focus. The benchmark's obsolete pre-sidebar navigation selectors were repaired before its passing run. Routine evidence is in `.artifacts/performance-sprint/`: `pytest-full.log`, `browser.log`, `browser-performance.json`, `browser-performance.log`, `polling-before.json` and `polling-after.json`.

`tests/test_postgres_batches.py` prepares queue concurrency/recovery contracts in random disposable schemas and exercises the same scenarios locally with SQLite. Reopened-store tests are not claims of actual container restarts. No dedicated test URL, Docker/Podman runtime or PostgreSQL client tools were available. **Sprint 3 remains partially complete:** live PostgreSQL load/concurrency acceptance, Linux container execution/signals, actual process-restart acceptance and the staging backup/restore drill remain. Follow [the updated operational checklist](SUPABASE_MIGRATION.md). No dependencies, model methodology or production data changed; nothing was committed or deployed.

Design Rationale: Nielsen's system-status principle preserves fast active progress and immediate local feedback; control and recovery retains cancellation and keyboard/disclosure focus; Doherty threshold retains the existing loading states for actions. Existing progress notices, disclosures, controls, CSS tokens and Plotly configuration are reused. Open design questions: none; manual accessibility acceptance remains separate.

### Chapter 3 and deployment reconciliation - 29 November 2026

The owner confirmed that cloud test environments are unavailable, authorized local work, and clarified that deployment remains Supabase/AWS without a separate Linux setup phase. References above to Linux/container checks record the earlier packaging plan; remaining runtime acceptance belongs to the chosen AWS hosting setup. No AWS service selection or deployment has been inferred.

The supplied **Production Finalization Capture**, sections 1–34, is reconciled in [THESIS_READINESS.md](../THESIS_READINESS.md). Its §30 description of synchronous web forecasting predates the implemented queue/supervisor/model-process architecture. Its ten unresolved analytical decisions remain explicit approval boundaries, including evaluation-unavailable policy. The 50-respondent, 25/25 split, six-point-scale system-evaluation design and ISO edition/terminology also need researcher/adviser confirmation. This is a documentation reconciliation, not approval of model settings or a fresh model/cloud test run.

### Provisional release preparation - 29 November 2026

The owner prioritized hosting with Supabase before the remaining methodology work and requested migration of existing local data. AWS hosting and the Supabase project still need creation; recurring budget and region remain unselected. Follow the [first-release runbook](SUPABASE_MIGRATION.md) for private configuration, migration before hosted startup, and live acceptance. Keep prototype labeling enabled.

Preparation now includes a read-only deployment preflight, an allowlisted source-package builder, and a migration tool that verifies all 14 application tables by row counts and content hashes. Import refuses an existing target schema and preserves accounts/password hashes, source bytes, saved results and history. No dependencies or model settings changed for this preparation.

The verified source package is `.artifacts/deployment/antipolo-aws-source-20261129.zip` (46 runtime files plus a manifest). The private recovery snapshot is `.artifacts/deployment/private-migration/state-20261129.sqlite3`, containing 313 rows across 14 tables; the signing key is backed up separately in the same private directory. These ignored local artifacts do not accompany a clone. The source package contains no local state or signing key. Take a fresh snapshot with local writers paused if data changes before cutover.

Verification for this preparation: **109 tests passed, 8 PostgreSQL tests skipped**, with seven existing Dash DataTable deprecation warnings. After the final SQLite connection-closing adjustment, the migration tests were rerun: **3 passed, 1 PostgreSQL test skipped** (a subset, not additional coverage). Logs are `.artifacts/deployment/pytest-full.log` and `migration-final-tests.log`. The source-package manifest was verified against runtime files; local migration inventory and backup integrity were checked. The browser results above belong to the earlier polling work; no interface behavior changed during deployment preparation.

The configured-environment preflight remains blocked by missing cloud settings. No image was built, no cloud database import or live worker/hosting check ran, and no paid resources were created. Existing local state remains available. Nothing was staged, committed, pushed or deployed. Account/project setup and a chosen budget are the next external inputs; final research-methodology decisions remain a later workstream.

### AWS Agent Toolkit setup - 29 November 2026

Installed AWS CLI 2.42.5 and uv 0.13.10 for the Windows user, authenticated the `default` profile through browser sign-in, and verified STS access. The selected project region is `ap-southeast-2`; the toolkit uses its required service endpoint in `us-east-1`. The interactive toolkit wizard completed successfully and its remote skills catalog was accessible.

The wizard installed 27 skill files in each detected tool location and configured AWS MCP for Codex, Claude Code and Cursor. Each generated entry now includes `AWS_MCP_PROXY_PROFILES=default`; other configuration values were preserved. New AWS experience rules were added to `AGENTS.md`, `CLAUDE.md` and `.cursor/rules/aws-agent-toolkit.mdc`, preserving existing instructions. Restart the coding tool to load the new MCP connection; this current session has not exercised MCP tools. CLI authentication/catalog verification and configuration parsing passed, as did `git diff --check`. No application code changed during toolkit setup.

AWS project access is ready; hosting selection/budget, Supabase setup, cloud migration and live dashboard deployment remain outstanding. No hosting resources were provisioned by this setup. For future AWS work, apply the new-experience rules and selected region instead of assuming the earlier Lightsail candidate is available or approved.

### Connected deployment preparation - 30 November 2026

Supabase MCP now works. Organization `Antipolo-dashboard` is on Free, project `vhmxfxbodhqrbaeumlxi` is healthy in `ap-northeast-1`, the database is 11 MB, and no application tables exist. Security advisors returned no findings. AWS browser authentication was renewed; the project remains `FREE`/`ACTIVE` with USD 100 credits and the previously recorded expiry. No cloud resources or application data were changed.

Prepared `deploy/buildspec.yml`, optional `--codebuild` source packaging and `deploy/lightsail-service.json`. Fresh packaging verification: 18 tests passed; shell/Python/JSON syntax checks passed. Cloud execution is not verified. See the [runbook](SUPABASE_MIGRATION.md) for the AWS CLI skeleton-validation limitation and build prerequisites. The recommended 2 GB Lightsail service is USD 40/month in credits plus build/storage usage; capacity and credential-handling choice was requested.

A private PowerShell input window was opened to save the Supabase session-pooler URI into ignored `deploy/.env`; it was still waiting at handoff. Script: `.artifacts/deployment/configure-supabase-private.ps1`. Do not print credentials or reset the Supabase database password to work around missing input. Next: receive private configuration, run read-only preflight, establish a dedicated application role and isolated test schema, rehearse the migration, then perform the requested migration and build/hosting acceptance. No new dependencies or model changes were made.
