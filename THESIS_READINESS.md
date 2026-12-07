# Chapter 3 reconciliation and methodology readiness

**The Prophet + XGBoost model family and twelve-month horizon are settled; the analytical methodology is still provisional.** The supplied Chapter 3 capture explicitly leaves ten decisions open. Its title, “Production Finalization Capture,” does not approve those settings or establish successful cloud deployment.

## Reconciliation source and scope

Reconciled on 29 November 2026 against the user-supplied **CHAPTER 3 — RESEARCH METHODOLOGY / Production Finalization Capture**, sections 1–34, and the current working tree. Original attachment: `Pasted text.txt`, attachment ID `a2265ff1-d014-432e-94cf-c6b69cf1ce2f`; SHA-256 `FB9646CBC9535DEBFCB054E11375857A274BA671B6D41885BA61906FB466E915`. Section references below refer to that supplied capture, not an independently retrieved or adviser-signed manuscript.

This reconciliation updates documentation only. It preserves the prototype configuration and distinguishes established requirements, current implementation, pending research approval and unverified deployment. The owner's deployment direction is **AWS application hosting/server-side execution plus Supabase PostgreSQL persistence**, with no separate Linux setup workstream.

## Established requirements and implementation alignment

| Capture sections | Established requirement | Current implementation / boundary |
|---|---|---|
| 1, 7–8, 23 | Prophet base plus XGBoost residual correction; standalone Prophet comparator; no alternative production model families | Implemented in [forecasting pipeline](dashboard/monthly/forecasting/pipeline.py) and [hybrid composition](dashboard/monthly/forecasting/hybrid.py). No silent fallback; tuning and correction rules remain provisional. |
| 2–6 | Antipolo city-level health-facility consultation counts, ages 5–19, 2016–2025; seven ICD-10 blocks; descriptive quality assessment | [Domain](dashboard/monthly/domain.py) and [data quality](dashboard/monthly/data_quality.py) preserve actual dates, explicit zeros, unavailable 2020/2022 and unknown outside-Top-Five values. All seven candidates enter the workflow; technical failures are recorded, not treated as academic exclusion. |
| 3, 24 | Researcher-verified CSV/XLSX, validation/preview and explicit administrator activation; retain source/version context | [Store](dashboard/monthly/store.py) preserves raw uploads and version metadata. Canonical fields include month name/number, source-year availability and annual Top-Five presence; not every derived field must be supplied as an input column. No automatic OCR or activation. |
| 14, 16 | Chronological evaluation, Prophet/hybrid comparison on the same periods, MAE/RMSE/MASE | Implemented provisionally in [evaluation](dashboard/monthly/forecasting/evaluation.py). Metric names are settled; exact folds/windows, residual construction and gapped-calendar MASE scaling are not approved. Held-out actuals are used for scoring, not fitting/tuning/scaling. |
| 17–19 | Twelve monthly forecasts, summed hybrid projected totals and descending rankings within one compatible horizon/context | [Forecast service](dashboard/monthly/services/forecast_service.py) and [ranking service](dashboard/monthly/services/ranking_service.py) implement these contracts. Fewer than five valid forecasts means Top Five unavailable; retain the full available ranking. Ranking covers represented ICD-10 blocks only, not all infectious diseases. |
| 20–21 | Explicit failures and reproducible run metadata; no incompatible result mixing | Runs retain dataset/run/group/model IDs, configuration snapshot/hash, cutoff/origin, twelve values, totals, evaluation and warnings. `evaluation_unavailable` is a nested evaluation status, distinct from forecast success/failure. Explicit configuration is captured; final approval must also document effective library defaults and dependency versions. |
| 22–26 | Nine modules, administrator/viewer roles, server-side permissions, exports, audience-scoped notifications | Implemented across [UI](dashboard/monthly/ui.py), [security](dashboard/monthly/security.py), [reports](dashboard/monthly/reports.py) and store/services. Exports preserve null/zero distinctions and provisional labels. |
| 27–28 | Iterative software development and white-/black-box verification | Automated coverage exists in [tests](tests/) and [real-model verification](tools/verify_prototype.py). Software sprint completion does not approve analytical settings or replace final verification evidence. |
| 29–30 | AWS/Supabase operational acceptance and durable execution | The separate worker is implemented locally; §30's synchronous-web-call description is outdated. AWS/Supabase operational acceptance remains open; see correction below and [deployment guidance](docs/SUPABASE_MIGRATION.md). |
| 31–32 | Researcher-approved system evaluation and bounded interpretation | Respondent/instrument choices remain research decisions. No diagnosis, causality, outbreak declaration, individual-school prediction or individual-patient interpretation is established by these city-level counts. |
| 33–34 | Freeze ten analytical decisions before production-final implementation | Still pending. The final workflow is a target, not evidence that leakage-safe residual generation or approved final evaluation is implemented. |

## Ten decisions still requiring explicit approval

The entries below describe the current default prototype, not recommended or approved final settings. Source: [PrototypeModelConfig](dashboard/monthly/forecasting/config.py); a configured override may differ and is recorded per run.

| # / capture sections | Current prototype | Decision to freeze |
|---|---|---|
| 1 — 9, 33 | In-sample residuals: observed values minus Prophet fitted estimates from the same training history | Exact chronological out-of-sample residual procedure, origins, refitting and usable error rows. The capture's final workflow calls for leakage-safe errors; it does not specify an approved procedure. |
| 2 — 10, 33 | Residual lags 1–12 in calendar months; at least five usable residual rows; rows with all lag values missing are skipped | Exact lag/seasonal/calendar features, unavailable-feature handling and minimum residual training history. |
| 3 — 5–6, 33 | Prophet uses observed real dates; XGBoost receives missing lag values as NaN; recursive residual predictions bridge trailing gaps only | Modeling treatment of gaps and recursion. Canonical unknowns remaining null, explicit zero preservation and real dates are already settled. |
| 4 — 11, 33 | Yearly seasonality enabled, weekly/daily disabled, additive mode, uncertainty samples zero; other Prophet constructor settings use library defaults | Explicit trend, seasonality and changepoint settings, fixed/tuned choices, search design and justification. |
| 5 — 12, 33 | XGBoost depth 6, learning rate 0.3, 1000 estimators, subsample/column sample 0.9, alpha/lambda 1; seed 12345, one thread | Fixed justified settings or chronological tuning/search procedure and reproducibility settings. |
| 6 — 13, 33 | Correction clipped to ±1 then multiplied by 0.1; Prophet baseline clamped at zero before addition; final hybrid clamped at zero | Exact correction scaling/clipping/bounds and the order of nonnegative handling. The conceptual base-plus-correction formula does not approve these prototype constants. |
| 7 — 14–15, 33 | Hold out each block's last reported year; at least 17 observed training months; fit comparison models on earlier observations | Exact training/validation/test windows, folds/origins, refitting, tuning isolation and treatment of differing block availability. This is not a universal fixed 2025 test year. |
| 8 — 16, 33 | MASE denominator is the mean absolute difference of available training-only pairs exactly 12 calendar months apart; absent/zero scale yields null | Final seasonal-naive reference, pair eligibility and undefined-scale behavior for gaps. MAE, RMSE and MASE themselves are established metrics. |
| 9 — 11, 33 | No uncertainty intervals; configuration rejects nonzero uncertainty samples | Whether to display intervals at all and, if so, their construction and validation for the hybrid. |
| 10 — 20, 33 | An unavailable evaluation can coexist with a successful future forecast and ranking eligibility; warnings retain the reason | Final forecast/ranking eligibility and presentation when valid evaluation cannot be completed. Do not infer a new academic inclusion gate. |

## Corrections needed in the Chapter 3 narrative

**Section 30 — execution architecture.** Replace the outdated synchronous-HTTP claim with:

> The web application submits a persistent queued forecast request through `ForecastService.submit`. A separate supervisor claims queued work and runs `ForecastService.run_all` inside an isolated model process. Persisted progress, heartbeat recovery, cancellation, late-write protection and retained batch history support this workflow. Local lifecycle verification has been performed; AWS and Supabase production operation still requires separate acceptance.

Evidence: [UI submission](dashboard/monthly/ui.py), [worker](dashboard/monthly/worker.py), [batch repository](dashboard/monthly/repositories/batch_repository.py), [runtime launcher](dashboard/monthly/runtime.py) and [lifecycle tests](tests/test_forecast_batches.py). `run_all` remains synchronous inside its worker/tool caller; it is not the web callback's execution path. A heartbeat alone is not the durability mechanism.

**Sections 9, 14, 15 and 34 — evaluation and fitting order.** Current outer holdout fitting/scaling excludes held-out observations, but residual targets inside the training subset remain in-sample. The unused `validate_error_rows` helper does not establish active out-of-sample residual generation. Treat §34 as a conceptual dependency diagram: final test observations must stay outside fitting, feature construction and tuning; approval must specify evaluation and any subsequent full-history forecast refit. Do not claim the current prototype meets the intended final residual procedure.

**Sections 20 and 33 — evaluation failure.** Preserve separate forecast and evaluation outcomes. An insufficient-history evaluation currently returns `evaluation_unavailable` with a component reason; the pipeline still attempts the full-history future forecast. A failure of that forecast is recorded separately. This behavior is implemented and tested, but its final research policy is decision 10 above.

**Section 31 — system evaluation.** The supplied design lists five selected quality areas, 50 respondents split 25 technical/25 non-technical, a six-point Likert scale and weighted mean. These are manuscript research-design choices awaiting researcher/adviser confirmation, not constraints this reconciliation imposes on the application. Confirm the ISO/IEC 25010 edition and its corresponding terminology before finalizing the instrument; this review does not select an edition or certify ISO conformance.

## Deployment and evidence boundary

Supabase PostgreSQL and AWS are now the immediate release priority. The owner explicitly chose to deploy the provisional application first and apply remaining research changes afterward, migrating existing local accounts/data/results. No hosting service or Supabase project exists yet. The ten methodology decisions block final analytical claims, not deployment with honest provisional labels. The existing Dockerfile is one prepared AWS packaging path, not a requirement to set up a separate Linux environment. AWS service/runtime choice and configuration must be established before live acceptance. Persistence, concurrency/recovery, migrations, failure handling, web/worker restarts, backups, secrets, logging and health checks remain required on the chosen AWS/Supabase setup.

The preceding local Sprint 3 verification recorded 88 passing pytest tests, seven skipped PostgreSQL cases, and passing browser regressions. Those are earlier engineering results, not fresh tests for this documentation reconciliation or final thesis/cloud evidence. Older source listings and canonical model runs in the [thesis audit](docs/thesis-program-listings/AUDIT.md) remain historical. See the [current handoff](docs/README.md) for evidence locations and outstanding accessibility acceptance.

## Finalization sequence

The first operational priority is the provisional AWS/Supabase launch in [the deployment runbook](docs/SUPABASE_MIGRATION.md). The research-finalization sequence below follows independently and need not delay that release:

1. Correct the manuscript's execution description and confirm the ten analytical choices plus the system-evaluation instrument.
2. Implement only the approved analytical changes with explicit configuration/model versioning. Preserve source observations and keep prototype results distinct from final results.
3. Verify chronological isolation, failure/evaluation behavior, all-seven attempts, common twelve-month ranking context and reproducibility using isolated tests and approved data/evaluation periods.
4. Complete the deferred Supabase/AWS acceptance when environments become available; software hardening alone does not finalize methodology.
5. Regenerate source listings and thesis verification evidence against the stabilized implementation, with exact settings, data signatures, limitations and test dates.

`PROTOTYPE_MODE=false` currently blocks generation; it does not implement or approve a final workflow. No methodology choice is silently resolved by this reconciliation.
