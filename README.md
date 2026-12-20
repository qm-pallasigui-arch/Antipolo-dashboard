# Antipolo monthly ICD-10 consultation dashboard

The finalized model family is **Prophet + XGBoost**. The application now executes a clearly labeled **provisional prototype** using the activated canonical dataset. Prophet is the base forecast and baseline comparator; XGBoost is the only residual learner. The owner-supplied `BRPM_Chapter1-5.pdf` documents fitted residuals, block-specific training/validation/test periods in Table 9, twelve-month forecasts and MAE/RMSE/MASE. The [Chapter 3 reconciliation](THESIS_READINESS.md) identifies specific manuscript/code conflicts and missing details; it supersedes the earlier interpretation that all ten methodology subjects were undecided. Reconciliation does not constitute methodology approval.

The owner has selected `TRACK-B-20261214-v1` for implementation preparation. The [preparation and approval record](THESIS_READINESS.md#track-b-selected-specification-and-preparation--14-december-2026) identifies the frozen configuration, seven-block partition checks and unexecuted candidate inventory. Researcher/adviser approval metadata is still required before operational replacement and experiments. Current operational settings remain provisional.

## Run

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

For a fresh environment use Python 3.12+ and `python -m venv .venv`, then install requirements. Do not recreate an existing environment with a different interpreter. The workspace's Python 3.14 environment was verified with Prophet 1.5.0 and XGBoost 3.4.1. Bootstrap the first administrator with `.venv\Scripts\python.exe -m dashboard.monthly.admin researcher`; it prompts for a password. Existing installations can use `run.bat`. Open http://127.0.0.1:8050.

## Data and access

Researchers manually extract and verify the DOH PDF/DOCX source, then upload CSV/XLSX. Required fields: year, month or month_number, icd10_block, icd10_description, consultation_count. Explicit null rows also require observation_status. Upload → validation → preview → Admin Confirm & Activate. No OCR, hidden bundled input or automatic dataset activation is used.

Data cover consultations among ages 5–19 in Antipolo City, within 2016–2025. Available reports are 2016–2019, 2021 and 2023–2025. The four states are observed, observed_zero, city_report_unavailable and outside_annual_top5. Explicit zero remains zero; unavailable 2020/2022 and absent annual Top-Five blocks remain unknown. Consultations are not necessarily confirmed cases or unique patients. Schools lack source identifiers and cannot be forecast individually.

All seven candidates undergo data-quality assessment and modeling using their available monthly observations: A00-A09, A15-A19, A80-A89, B00-B09, B25-B34, B85-B89 and B90-B94. Historical source Top Five is separate from projected rankings. Admins upload/activate data and execute forecasts; viewers read results and generate reports. Security checks apply server-side.

## Prototype execution

`PROTOTYPE_MODE=true` by default. In Forecasting, choose **Generate forecasts and rankings**. The batch assesses all seven candidates and passes every block to the fixed hybrid workflow. Every run stores `is_prototype=true`, `methodology_status=provisional`, the configuration snapshot/hash, dataset signature and run/group IDs. The Dashboard, Forecasting, Model Performance, Reports and Notifications distinguish prototype results.

Forecast progress is stored server-side and refreshed every two seconds while queued, running or cancelling. Idle tabs check every ten seconds; local actions and page navigation refresh status immediately. An already-open idle tab discovers another session's new batch on its next check, then uses two-second updates (background browser throttling may delay timers). A database lock permits one active batch for a dataset, mode, model version and configuration. The status shows processed/completed/failed counts, current group, elapsed time and a batch reference. Partial failures use warning styling. Forecast dates refer to the dataset endpoint, not today's date; earlier rankings are labeled when a newer batch has not replaced them.

Generation requests persist a queued batch and return immediately. A separate worker claims one queued batch at a time per database and supervises an isolated model process. `python app.py` and `run.bat` start the local worker automatically; direct WSGI launches require a separate `python -m dashboard.monthly.worker` process with the same database, schema and model configuration. The Docker launcher starts both services; Procfile deployments must enable both web and worker processes. A missing worker leaves an honest queued status, never a fabricated success.

Workers renew a heartbeat every 20 seconds. A heartbeat older than 120 seconds is marked interrupted; late results cannot overwrite a newer batch. There is a 30-minute execution deadline and a 180-second limit per CmdStan optimization. The supervisor stops the model process tree on cancellation, deadline expiry, dataset replacement or shutdown. Windows uses a kill-on-close Job Object; POSIX uses a dedicated process group and a parent-pipe watchdog. These are execution safeguards, not model-selection thresholds. Temporary-file access is checked before fitting. Interrupted work requires an explicit rerun; queued requests survive restarts. Changed worker configurations reject incompatible queued requests rather than changing their model settings.

Administrators can confirm **Cancel forecast**; dismissing the confirmation keeps it running. Cancellation retains completed forecasts and earlier rankings, prevents remaining writes, and publishes no new ranking. Ranking publication and terminal batch status are committed together. Run details shows the latest 20 batch summaries; all newly created batch records are retained. The latest legacy slot is archived when updated/replaced, but overwritten historical slots cannot be reconstructed. Refreshing, closing a tab or signing out does not cancel a batch.

Settings are centralized in `PrototypeModelConfig`; `PROTOTYPE_CONFIG_PATH` optionally loads a JSON object with overrides. The supplied script's yearly Prophet seasonality, XGBoost parameters, twelve lags, seed 12345, one thread, correction clip ±1 and weight 0.1 remain **PROVISIONAL_MODEL_CONFIG**. Coverage is descriptive and never gates modeling. Residual fitting requires five usable rows; the provisional evaluation requires 17 pre-test observations (`min_evaluation_observations`). These are technical model/evaluation checks, not research inclusion rules.

Actual first-of-month timestamps are preserved. Prophet fits only observed values at actual dates. Residual lag features use calendar months and native missing-value handling; canonical gaps are never compressed, zero-filled or interpolated. The provisional residual method is in-sample. Trailing gaps before the common forecast origin may be bridged with predictions only. The baseline comparison holds out the last reported year generically, and MASE scaling uses training data only. Undefined MASE is null. No uncertainty interval is claimed.

Every successful block stores twelve individual future-month values. Projected totals sum those values. Rankings require a common dataset, group, mode, configuration and forecast calendar. All valid blocks are ranked. **Fewer than five successes produces Projected Top Five unavailable**, with no invented ranks; the full available ranking remains inspectable. The Projected Top Five is limited to forecastable ICD-10 blocks represented in the supplied 2016–2025 DOH Top-Five dataset.

No failed component silently substitutes another algorithm. Statuses include hybrid_completed, prophet_failed, xgboost_insufficient_history, xgboost_failed and forecast_failed. Prophet-only fallback is reserved but not used. Old prototype engines and incompatible configuration results cannot populate current views. `PROTOTYPE_MODE=false` blocks generation of final results and hides provisional results rather than relabeling them.

## Persistence and cloud

Without a cloud connection, local development uses `.monthly/state.sqlite3` (`MONTHLY_DB` overrides it). Set `MONTHLY_DATABASE_URL` to a Supabase PostgreSQL direct/session-pooler connection string to route **all structured application persistence** through the PostgreSQL boundary. It requires SSL and uses a private schema, default `antipolo_app`; set `MONTHLY_SECRET_KEY` for cloud sessions. A failed configured cloud connection never falls back silently to SQLite.

The interim release targets **Render Free for the website, Supabase Free for persistence, and the owner's computer for the forecast worker**. AWS hosting is deferred to preserve credits; its prepared configuration remains available for the later move. On 1 December, all 313 local rows across 14 tables were copied and verified in Supabase, including existing accounts, datasets and saved results. The original SQLite source and recovery backups are preserved. The restricted runtime connection and application smoke checks pass. The Render website is live; public HTTPS health, login-page and anonymous access checks pass. Administrator navigation checks have passed; viewer timing and local-worker acceptance remain open. See [migration/deployment](docs/SUPABASE_MIGRATION.md) for dated results, the Render blueprint, private configuration and local worker commands. Final research settings can follow this clearly labeled provisional release. No separate Linux setup is required. Avoid divergent local and cloud writes after the snapshot.

## Verification and provenance

The post-grading interface changes are included in the **17 December runtime release (`cdc6e14`)**. The source commit at the time of this review was `dc5d719`; research approval and methodology gates remain separate from publication. See the [current reconciliation](THESIS_READINESS.md#post-grading-reconciliation--13-december-2026) for the official 51/100 baseline, criterion evidence and release gates. These changes add forecast explanations, an all-seven summary, metric interpretation, filterable data review and technical/non-technical reports.

Two-factor authentication uses the approved PyOTP and cryptography dependencies. A separately generated private `MONTHLY_MFA_KEY` enables mandatory authenticator enrollment/verification for **every account**, with single-use recovery codes. It must differ from `MONTHLY_SECRET_KEY`; configuring it invalidates password-only sessions. Existing enrolled accounts fail closed if the encryption key is unavailable. The cloud schema upgrade, key backup and recovery procedure must be verified before rollout; see [MFA deployment preparation](docs/SUPABASE_MIGRATION.md#two-factor-rollout-preparation--13-december-2026). The key has not been configured or published by this reconciliation.

Routine screenshots and performance output belong in ignored `.artifacts/`, not in commits. See [repository hygiene and safe cleanup](docs/REPOSITORY_HYGIENE.md).

```powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m pyflakes dashboard/monthly tests
.venv\Scripts\python.exe tests/browser_monthly.py
```

The Supabase integration test is skipped unless a dedicated `TEST_SUPABASE_DATABASE_URL` is set. The browser check uses synthetic data and real prototype fitting in an isolated database. `tools/verify_prototype.py` also verifies real model execution without modifying active application state.

See the [documentation index](docs/README.md), [architecture](ARCHITECTURE.md), [methodology status](THESIS_READINESS.md) and [data dictionary](docs/MONTHLY_DATA_DICTIONARY.md). The [thesis audit](docs/thesis-program-listings/AUDIT.md) records verification and limitations. Superseded documents, legacy implementations and one-time migration scripts are preserved in the [history archive](archive/README.md). The original tuning script remains separately available with its SHA-256 under `archive/model_development/`. Archives are excluded from imports, default tests and deployment.
