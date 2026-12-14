# Chapter 3 reconciliation and methodology readiness

**14 December 2026 — Track B selected for preparation:** the owner selected `TRACK-B-20261214-v1`. The [preparation and approval record](#track-b-selected-specification-and-preparation--14-december-2026) records the frozen configuration, verified partitions and unexecuted candidate inventory. Academic approval metadata and operational implementation remain pending. The earlier proposal and December 13 reconciliation below preserve the design and original manuscript evidence; their open-choice language is historical, not a request to restart design selection.

**The manuscript already specifies substantial methodology.** The current [document-versus-code report](#chapter-3-decision-report-for-researcheradviser-approval) reconciles `BRPM_Chapter1-5.pdf`, supplied by the owner, with the December 13 capture-based report, canonical data and executable code. It supersedes the earlier interpretation that all D01–D10 subjects were entirely undecided. Documentation status is separate from researcher/adviser approval and verified implementation.

## Reconciliation source and scope

Chapter 3 in the PDF is the manuscript evidence for this reconciliation. The earlier **Production Finalization Capture**, attachment `a2265ff1-d014-432e-94cf-c6b69cf1ce2f`, SHA-256 `fb9646cbc9535debfcb054e11375857a274ba671b6d41885ba61906fb466e915`, is a separate source that conflicts with the manuscript on residual generation and the extent of already-specified evaluation dates. Neither source is silently treated as an academic amendment of the other. The earlier report is superseded by the manuscript reconciliation and Track B proposal retained in this document. Duplicate generated packages were removed on 14 December 2026 at the user's request.

Established manuscript choices include seven source blocks, real monthly dates, valid zeros and unknown missing reports; Prophet plus XGBoost; fitted residual extraction; chronological block-specific partitions in Table 9; additive hybrid output with a zero floor; twelve-month totals and MAE/RMSE/MASE. Exact conflicts and missing details are listed below. No algorithm, source observation, dependency, approval, commit or deployment changed during this reconciliation.

## Deployment and evidence boundary

The provisional website uses Render with Supabase; AWS hosting remains deferred. Post-grading security/report/interface changes and their staging/recovery requirements are documented separately in [the deployment runbook](docs/SUPABASE_MIGRATION.md) and [current handoff](docs/README.md). Passing software tests does not approve research methodology. The web application queues work for a separate supervised worker; a synchronous web-fitting description is outdated. Current report audiences omit detailed Data Quality sections while retaining provenance and availability, unlike the manuscript's older report-description text. These operational differences do not authorize model-design changes.

## Finalization sequence

The owner has selected v1; do not restart methodology selection. Complete the researcher/adviser approval record for the frozen specification and dataset, then implement the exact selected operational procedure, verify isolation, execute validation before testing, and reconcile actual outputs with the manuscript. The owner's directive explicitly makes operational replacement conditional on that record. `PROTOTYPE_MODE=false` remains a block on generation, not an implemented final methodology. Operational staging remains separate.

## Post-grading reconciliation — 13 December 2026

The evaluator awarded **51/100: frontend 20/40 and backend 31/60**. Individual criterion awards were not supplied and remain unknown. The detailed criteria total 97%; Backend Disease Trends lacks a specified 2% allocation and Model Performance & Evaluation lacks 1%. Those points have not been redistributed. Implementation readiness below is not a new grade.

The review covers all **83 supplied criteria**. Local evidence is in the ignored artifact directory; retain or export it separately for presentation because it is not included in Git:

- [Complete delivery report, issue backlog and release gates](.artifacts/post-grading-20261212/reconciliation.md)
- [Criterion-by-criterion table](.artifacts/post-grading-20261212/criterion-reconciliation.md) and [detailed CSV](.artifacts/post-grading-20261212/criterion-reconciliation.csv)
- [Exact current program listings](.artifacts/post-grading-20261212/current-listings/PYTHON_CODE_LISTINGS.md) and [source/evidence hashes](.artifacts/post-grading-20261212/current-listings/listing-manifest.json)

| Area | Current readiness | Remaining acceptance |
|---|---|---|
| Forecast presentation and all-seven summary | Implemented locally; real synthetic forecasts, preserved gaps and explicit failures verified | Hosted review; no final research claim |
| Model performance interpretation | Local metric context, signed comparison and valid MASE reference implemented | Specific remaining manuscript conflicts/details below; no universal MAE/RMSE thresholds |
| Data review | Counts, status/version, categorized warnings and column filters implemented | Full rejected-upload issue inventory; validator still stops at first error |
| Reports | Technical/non-technical HTML/JSON/CSV implemented; detailed quality sections removed, provenance retained | Actual print pagination and hosted acceptance |
| Two-factor authentication | Real TOTP, encrypted secrets, one-use recovery, revocation and local concurrency verified | Private key, operational recovery and new schema/concurrency on Supabase staging; not live |
| Database | Live read-only pre-MFA schema audit and local snapshot upgrade verified | Isolated PostgreSQL writes, migration, backup/restore and recovery acceptance |
| Interface and help | Existing components reused; browser layouts and selected keyboard checks recorded | Human assistive-technology/content acceptance; full WCAG audit not claimed |

Previously executed post-grading full-suite result (not rerun for this documentation audit): **178 passed, 13 skipped**. All skips require the dedicated staging connection, which is not configured in this shell. The final full dashboard browser regression and the separate MFA browser check passed. Earlier overlapping runs, screenshots and failed attempts are detailed in the delivery report. No active accounts or datasets were used as test fixtures. Model settings and the official grade remain unchanged.

## Chapter 3 decision report for researcher/adviser approval

**Documentation-first reconciliation, 13 December 2026.** Source: the owner-specified [BRPM_Chapter1-5.pdf](BRPM_Chapter1-5.pdf), SHA-256 `bcf3b2ee4b383d2e77ad294a6d4e77f916584976cbe3a1db3c33516c7bc27fc9`. The manuscript contains 160 PDF pages. References below give **printed page first, PDF page second**; Chapter 3 occupies printed pp. 55–136 / PDF pp. 62–143. Table 9 and Figures 43–44 were visually inspected, not inferred from OCR. Line wrapping in quotations is normalized; wording is retained. This source supersedes the earlier capture-only interpretation, not the researcher's authority. No methodology approval or forecasting change is made.

### Corrected decision summary

“Documented” describes source evidence, not academic sign-off. “Conflicting” identifies the specific competing source/code claim below. Missing implementation precision does not reopen the entire design.

| ID | Subject | Reconciliation status | Explicitly established / remaining issue |
|---|---|---|---|
| D01 | Residual generation | Documented but Conflicting | Manuscript specifies actual-minus-fitted residuals; active code agrees. Earlier finalization capture and December 13 proposal call for chronological out-of-sample errors. Reconcile that conflict without silently replacing the manuscript method. |
| D02 | Features and usable history | Partially Specified | Prior residual lags and annual spacing are explicit; Figure 44 labels t−1, t−2, t−12. Complete lag list and minimum usable rows are not stated. |
| D03 | Missing months and recursion | Partially Specified | Real dates, no imputation/zero filling and native missing-feature handling are documented. Multi-step residual recursion and long-gap initialization are not fully specified. |
| D04 | Prophet configuration | Partially Specified | Additive, piecewise-linear trend and Fourier seasonality are documented. Exact settings and a reproducible tuning protocol are absent. |
| D05 | XGBoost configuration | Partially Specified | Autoregressive residual trees, regularization and missing-feature split directions are documented. Numeric parameters and selection protocol are absent. |
| D06 | Hybrid combination | Documented but Conflicting | Manuscript specifies addition and zero flooring; code also clips residual correction to ±1 and weights it by 0.1. Figure 44 has mislabeled outputs. |
| D07 | Training/validation/test periods | Documented but Conflicting | Seven-row Table 9 and its rule exist; preceding prose, A80–A89 overlap, some figure captions and current absence of validation conflict. |
| D08 | MASE reference | Partially Specified | Seasonal-naive scaling from training/refit data and pooled aggregation are documented. Calendar-gap pairing, exact m, undefined-scale handling and phase-specific denominator need precision. |
| D09 | Uncertainty intervals | Not Specified | No Chapter 3 interval construction, coverage level or calibration protocol found. Point-only code is not an explicit manuscript decision to omit intervals. |
| D10 | Unavailable evaluation and ranking | Documented but Conflicting | All-seven attempts and twelve-month ranking are documented, but ineligible-block test cases persist; successful-forecast/failed-evaluation eligibility is not specified. |

### D07 — Table 9, all seven rows and observed targets

**Exact prose, Block-Specific Data Segmentation, printed p. 63 / PDF p. 70:**

> Both eligible blocks use the same chronological split because they share identical reporting years. The training set covers all reported months from 2016 to 2024 (84 observations), and the validation set covers all 12 months of 2025.

**Exact Table 9 note, printed p. 64 / PDF p. 71:**

> Testing uses each block’s most recent reported year, validation uses the reported year immediately before it, and training uses all earlier reported years.

The following are **literal Table 9 entries**, including its inconsistent A80–A89 row. Counts were computed from the actual canonical CSV and checked against the XLSX, not inferred from the prose. Every observed training year below has January–December present, with explicit zeros retained. Each listed validation and test year also has January–December observed. “Unknown years” have zero observed targets and are not silently filled.

| Block | Table 9 training | Validation | Test | Observed training years; count | Unknown years inside printed training range | Validation/test observed months |
|---|---|---|---|---|---|---|
| A00–A09 | 2016–2023 | 2024 | 2025 | 2016, 2017, 2018, 2019, 2021, 2023; **72** | 2020, 2022 | 12 / 12 |
| B00–B09 | 2016–2023 | 2024 | 2025 | 2016, 2017, 2018, 2019, 2021, 2023; **72** | 2020, 2022 | 12 / 12 |
| B25–B34 | 2017–2023 | 2024 | 2025 | 2017, 2018, 2019, 2021, 2023; **60** | 2020, 2022 | 12 / 12 |
| A15–A19 | 2016–2023 | 2024 | 2025 | 2016, 2019, 2021, 2023; **48** | 2017, 2018, 2020, 2022 | 12 / 12 |
| B85–B89 | 2016–2017 | 2018 | 2021 | 2016, 2017; **24** | None | 12 / 12 |
| B90–B94 | 2016–2017 | 2018 | 2019 | 2016, 2017; **24** | None | 12 / 12 |
| A80–A89 | 2023-2024 | 2024 | 2025 | 2023, 2024; **24**, including **12 overlapping validation months** | None | 12 / 12 |

The first five rows are on printed p. 63 / PDF p. 70; the last two are on printed p. 64 / PDF p. 71. Exact Note-column entries: A00–A09, B00–B09 and B25–B34: “Clean”; A15–A19: “Gap in 2017–2018”; B85–B89: “24-month gap between the end of the refit window and the test year”; B90–B94: “Clean, but the test year is 2019”; A80–A89: “Short years for training, results may degrade.” “Clean” must not be read as a gap-free calendar history. Table 8's seven observation counts and consultation totals also match the canonical file exactly, supporting that this is the manuscript's dataset; this does not verify the manuscript's model-result tables.

**Contradictions and limits:**

1. The p. 63 prose describes two eligible blocks, 84 training months and 2025 validation. Table 9 describes seven blocks, distinct validation/test years and different training counts. The 84-month figure matches A00–A09/B00–B09 through 2024, i.e. the union of their printed training and validation periods; it does not describe every block's initial training. Treat this as contradictory text, not permission to invent a universal 2025 split.
2. Six Table 9 rows conform to its note when ranges mean **reported months only**. A80–A89 does not: under the note, initial training would be 2023, validation 2024, test 2025. The printed 2023–2024 range could describe a later refit, but the column says Training and other rows exclude validation. It must be explicitly adjudicated, not silently corrected.
3. A80–A89's note-consistent initial training has 12 observed months. The current `features.generate_residual_training_data` waits twelve calendar months before forming targets, so such a training partition yields **zero** eligible residual feature rows, below the configured five-row minimum. There are also no observed twelve-month training pairs for validation MASE. This is an implementation/design feasibility issue; it does not justify contaminating validation with its own targets. No model fit is needed to establish these counts.
4. B85–B89 has no observed targets in 2019–2020 between its refit endpoint and 2021 test. A refit through December 2018 predicts January–December 2021 at lead months **25–36**, not 1–12. Its Table 9 note already acknowledges the 24 missing intervening months. Clarify twelve scored target months versus a maximum twelve-month lead claim; the missing bridge method remains unspecified. B90–B94 tests in 2019. Neither block has observed 2025 targets.
5. Figures 39–40 (printed pp. 101–102 / PDF pp. 108–109, B85–B89) and Figures 41–42 (pp. 104–105 / PDF pp. 111–112, B90–B94) call the lower panel the “2025 test window (shaded).” That contradicts Table 9 and canonical availability. Do not shift observations to 2025; correct captions after checking the originating runs. These figures are not fresh execution evidence.

**Current code:** [evaluation.py](dashboard/monthly/forecasting/evaluation.py), `build_chronological_split`, lines 19–30, uses each block's last observed year and all earlier observations, with no validation selection stage. Test years match Table 9 for all seven blocks. Its pre-test observation counts are A00 84, B00 84, B25 72, A15 60, B85 36, B90 36, A80 24. These counts match training-plus-validation unions, but code agreement with a potential refit window is **not evidence that validation/tuning occurred**. `PrototypeWorkflow` subsequently fits the future forecast on all available observations.

**Minimum correction:** retain Table 9 as the existing design specification; ask which conflicting wording governs, resolve A80's initial-training/refit distinction and feasible validation, then implement the missing validation → freeze → refit → untouched-test stages. Record exact observed date manifests and gap horizons. No new generic split search or universal 2025 test proposal is warranted. Clarify whether the historical test metrics were used to select the model family in the Trade-off/Sensitivity Analysis, or reported only after selection; the manuscript does not establish an untouched final-test selection history.

### D01 — Residual definition and leakage boundary

**Exact evidence, Algorithm Implementation / Prophet Model, printed p. 113 / PDF p. 120:**

> After fitting the historical data, Prophet generates a linear-seasonal base forecast for the future months and computes the fitted values and actual observed monthly consultation counts are extracted as the residual error series.

The sentence is grammatically incomplete, but **Figure 43, p. 114 / PDF p. 121 explicitly labels “Extract Residuals” and “Actual - Fitted.”** That resolves the operative residual definition as fitted residuals. The generic glossary definition “estimated or predicted” on p. 54 is less specific and does not override the implementation figure.

**Exact outer-evaluation statement, Testing of the Model, p. 117 / PDF p. 124:**

> Each eligible ICD-10 block, the model is fitted using only the months reported before a forecast origin and is scored on the months that follow, so that future observations never influence training (Inam et al., 2026; Oikonomou & Damigos, 2025).

**Explicit specification:** Prophet fitted residuals are used to train the residual learner; validation/test forecasts must originate before their scored observations. The manuscript does **not** state that every residual training target is an out-of-sample rolling-origin forecast error. These are different stages and are not inherently contradictory.

**Code evidence:** [prophet_model.py](dashboard/monthly/forecasting/prophet_model.py), `generate_prophet_base`, lines 25–40, fits history and predicts the same history. [features.py](dashboard/monthly/forecasting/features.py), lines 9–27, subtracts those fitted estimates from actuals. [pipeline.py](dashboard/monthly/forecasting/pipeline.py), lines 21–27, fits XGBoost on those rows. `config.py` explicitly selects `in_sample`. The `validate_error_rows` helper has no operational caller.

**Conflict:** the finalization capture (§9/§33) and earlier December 13 report proposed chronological out-of-sample residuals. That is not what Figure 43 specifies. The current code is consistent with the manuscript's residual *type*. The status is **Documented but Conflicting across sources**, not a claim that fitted residuals necessarily violate the manuscript's outer chronological evaluation.

**Missing implementation precision:** for each validation/test experiment, specify the allowed fitting partition; fit Prophet and construct all residual labels/features only within it; tune only against the designated validation outcomes; freeze settings before final testing; then recompute fitted residuals on the permitted refit window. Do not compute full-series fitted residuals once and reuse them in earlier evaluation partitions. Do not feed held-out actual residuals into a fixed-origin multi-step forecast. Record actual versus recursively predicted lag values, cutoff and target dates. Perturbing final-test values must not change pre-test fitting, tuning or scaling artifacts. Current outer splitting supports part of this separation, but no validation/search stage is implemented.

**Minimum correction:** explicitly write `e_t = y_t − fitted_Prophet(t)` within the allowed training/refit partition and document the above boundaries. Withdraw the earlier recommendation to silently replace fitted residuals. Researcher/adviser adjudication is limited to whether the newer capture intentionally supersedes Figure 43; only if it does would origin schedule, initial history and rolling-error generation become new method decisions. No new residual-family choice is needed merely to implement the manuscript.

### D02 — Residual features and usable history

**Exact evidence, XGBoost and Hybrid Integration, p. 115 / PDF p. 122:**

> The input features are constructed using the time-lagged values of the Prophet residuals from prior time steps. This structural transformation allows the trees to learn from both recent short-term autocorrelations and recurring annual patterns spaced twelve months apart.

**Figure 44, p. 116 / PDF p. 123:** visible inputs are “Lag t-1,” “Lag t-2,” and “Lag t-12,” each labeled “Lagged Residual.” This establishes those illustrated lag positions and annual spacing; it does not explicitly enumerate t−3 through t−11. The diagram does not state a minimum number of residual rows.

**Code:** [config.py](dashboard/monthly/forecasting/config.py), lines 29–31, and [features.py](dashboard/monthly/forecasting/features.py), `lag_features`, use every calendar lag 1–12, retain partially missing rows, skip all-missing rows and require five usable targets. No separate calendar/external regressors are supplied. Table 10, p. 81 / PDF p. 88, states “The models rely only on past consultation counts and do not use rainfall, temperature, vaccination coverage, or other external variables.” Thus adding external predictors is not a missing implementation task.

**Status: Partially Specified.** Exact complete lag list, retention rules and minimum usable history remain missing; the feature family is documented. The p. 115 claim of “84 available months” is not valid for every block or Table 9 training partition.

**Minimum correction:** enumerate the intended calendar lags and minimum usable training rows, reconcile the count wording with Table 9, and record insufficient-history outcomes. Research approval is needed for the unspecified feature/history choices, particularly the A80 feasibility issue, not for whether to use residual lags at all. Do not add month indicators or reduce lags merely to make that block pass.

### D03 — Missing months and model-only recursion

**Exact evidence, Statistical Profiling, p. 62 / PDF p. 69:**

> Because the DOH document states that no Antipolo reports were available for 2020 and 2022, these years remain missing in the timeline and are not filled with zeros or imputed values.

**Data Provenance and Preprocessing, p. 60 / PDF p. 67:**

> Did not assign zero values to a block in a year when it was absent from that year’s Top 5, because its actual consultation counts are unknown.

> Retained values explicitly reported as zero as valid observations.

**XGBoost and Hybrid Integration, p. 115 / PDF p. 122:**

> Additionally, XGBoost learns default split directions for missing feature values, further reinforcing its robustness against data sparsity.

**Explicit and consistent:** canonical missing/zero semantics, actual dates, no historical imputation and a missing-feature-capable learner. `adapter.observed_frame`, `features.lag_features` and the canonical files agree. These are not fresh approval questions.

**Unspecified implementation behavior:** [xgboost_residual.py](dashboard/monthly/forecasting/xgboost_residual.py), `predict_residuals`, lines 20–36, recursively predicts every month after the last observed residual, including gaps before requested targets. It never writes them as canonical observations. The manuscript does not define this recursion, initialization, maximum extrapolation span or all-missing-lag behavior. Table 9 acknowledges B85's refit/test gap but not the bridge algorithm. **Status: Partially Specified.**

**Minimum correction:** retain the already documented no-imputation policy and explicitly specify model-only recursive state and long-gap forecast leads. Research approval concerns that missing forecast-generation policy, not changing unknown source counts to zero or revisiting whether to impute them.

### D04 — Prophet configuration and tuning

**Exact evidence, Prophet Model, p. 113 / PDF p. 120:**

> In this mathematical framework, 𝑔(𝑡) represents the trend component utilizing a piecewise linear model.

> The 𝑠(𝑡) component models the repeating seasonal patterns such as peaks during the rainy season using a sum Fourier terms (sine and cosine functions).

The printed additive equation is `y(t) = g(t) + s(t) + h(t) + ε(t)`. The same paragraph says “The ℎ(𝑡) component accounts for irregular holiday or event affects, while ε(𝑡) represents the unexplained noise.” Figure 43 shows trend and seasonality branches. Table 10, p. 81, mentions “tuning Prophet”; it does not supply a grid or selected parameters.

**Code:** `config.py` enables yearly seasonality, disables weekly/daily components, uses additive mode and zero uncertainty samples; `generate_prophet_base` supplies no holiday/event table or external regressor. The basic family agrees. The general h(t) description is not proof that holiday effects were actually fitted; either identify the study's supplied events or describe that term as unused. Exact changepoint/seasonality priors, Fourier order, search candidates, scoring/tie rule and selected parameters are absent from Chapter 3.

**Status: Partially Specified. Minimum correction:** retain the documented additive piecewise-linear/Fourier design. Recover the original configuration and tuning evidence if it exists and document it; do not redesign it from library defaults. If absent, approve only the missing parameter/selection protocol, using the resolved Table 9 validation partition. Recording version/seed/effective settings is implementation work; choosing new values or holiday inputs is a research decision.

### D05 — XGBoost configuration and tuning

**Exact evidence, XGBoost and Hybrid Integration, p. 115 / PDF p. 122:**

> During training, the gradient-boosting algorithm minimizes a regularized function.

> A distinct advantage of XGBoost for this specific epidemiological study is its built-in regularization term, which penalizes overly complex trees by restricting both the number of leaves and the magnitude of the leaf scores.

Table 10, p. 81 / PDF p. 88, explicitly refers to “XGBoost tuning on short monthly series.” It provides no numeric setting or tuning table.

**Code:** `config.py`, lines 40–41: depth 6, learning rate 0.3, 1000 estimators, row/column subsampling 0.9, alpha/lambda 1. `fit_xgboost_residual_model` passes these with seed 12345 and one thread, then calls `fit(features, targets)` without a validation set, search or early stopping. These constants are implementation facts, not manuscript-established optimal parameters.

**Status: Partially Specified. Minimum correction:** retain XGBoost residual trees and the stated regularization/missing-feature approach. Recover and document original settings/search evidence; if unavailable, approve the missing numerical and validation-selection specification. Do not introduce early stopping or a new search method without approval. Freezing a reproducible configuration and logging it is implementation detail; selecting it is methodological.

### D06 — Correction scaling, clipping and nonnegative output

**Exact evidence, XGBoost and Hybrid Integration, pp. 115–116 / PDF pp. 122–123:**

> In the final integration stage, the linear-seasonal baseline forecast from Prophet is mathematically summed with the residual correction from XGBoost.

**Testing of the Model, p. 117 / PDF p. 124:**

> Forecasts were given a minimum of zero.

**White Box Testing, p. 118 / PDF p. 125:** “the hybrid combination with zero-flooring”. Addition and nonnegative output are already documented. No numerical shrinkage weight or correction clip is supplied.

**Code conflict:** `pipeline.combine_forecast`, lines 12–18, applies `0.1 × clip(predicted_residual, −1, 1)`, floors the Prophet baseline before addition, then floors the hybrid. The applied correction cannot exceed 0.1 consultation per month in magnitude. This is not simply the documented addition of the raw predicted residual. Figure 44 also mislabels the XGBoost output “Seasonality s(t) / Fourier Terms” and final output “Base Forecast / Linear-Seasonal,” contradicting its own caption about residual correction and hybrid recombination.

**Status: Documented but Conflicting. Minimum correction:** treat addition plus final zero floor as the documented method; correct diagram labels. Resolve whether the prototype's extra shrinkage/clipping was an intentional research amendment or an implementation departure. Record the exact floor order for the baseline comparator and hybrid. Do not frame direct addition as an entirely new candidate, and do not silently remove the current constants in this documentation task.

### D08 — MASE reference and missing calendar pairs

**Exact evidence, Evaluation Metrics, p. 79 / PDF p. 86:**

> Mean Absolute Scaled Error (MASE) measures the accuracy of forecasts by comparing the model's absolute forecast errors to the mean absolute error of a seasonal naive forecast on the training set (see Formula 3).

Formula 3 defines “m = The seasonal period length,” `i` over the test set and `j` over baseline data; it does not give m a numeric value. Its notation uses n in both sums/normalization without clearly distinguishing test length from training length. Do not apply it literally to compressed rows across missing years.

**Trade-off Analysis, p. 85 / PDF p. 92:**

> MASE expressed each model’s error relative to that of a seasonal naive forecast computed from the same block’s refit window.

**Table 19 note, p. 108 / PDF p. 115:**

> Pooled RMSE is the square root of the mean of the squared block RMSEs, and pooled MAE and MASE are the simple means of the block values, across all seven blocks.

**Explicit:** training/reference scaling, seasonal-naive benchmark, refit-window reference for reported final test results, and the pooled aggregation rule. These are not undecided metric-family or aggregation choices. Training-only versus refit wording can describe different evaluation phases, rather than a contradiction, but those phases need to be named.

**Code:** `training_mase_scale`, lines 33–38, averages absolute differences of observed training pairs exactly twelve calendar months apart, returns null for absent/zero scale; `metrics` applies the same scale to Prophet and hybrid. It does not persist a complete pair manifest. No pooled aggregation is performed in this active evaluation function. Current pre-test refit-equivalent pairs exist for all seven blocks; this does not establish availability in every initial validation-training partition (A80's note-consistent 2023 training has none).

**Status: Partially Specified. Minimum correction:** use separate training/test sample symbols, document m and the available calendar-pair denominator rather than compress dates, distinguish initial-validation from final-refit scales, and record pair counts and null cases. Approval is limited to the unspecified gap/undefined-scale policy and treatment of unavailable metrics in the already-defined pooling; metric names, seasonal reference and stated pooling formula need no new design decision. Do not promise that low or zero counts always give a defined MASE.

### D09 — Uncertainty intervals

**Nearest relevant statement, Project Design, p. 65 / PDF p. 72:**

> The system will generate monthly case-count forecasts for each forecastable ICD-10 block for a maximum horizon of twelve months.

Neither this statement nor the Algorithm Implementation/Evaluation/Testing sections specifies an interval procedure, nominal coverage, calibration set or hybrid coverage evaluation. Chapter 3 text was searched for interval, confidence and uncertainty language; the inspected model figures show forecast lines/test-window shading, which is not an uncertainty interval. There is no exact interval specification to quote.

**Code:** `uncertainty_samples=0`, with configuration rejecting nonzero values. **Status: Not Specified.**

**Minimum correction:** keep existing point outputs during reconciliation. If interval scope needs closure for the final thesis, confirm point-only scope and state the limitation; adding intervals is an optional scope/method amendment requiring its own specification. Do not assume Prophet intervals automatically describe the corrected hybrid, and do not treat absence of an interval method as a defect in the documented point-forecast pipeline.

### D10 — Forecasting/ranking when evaluation is unavailable

**Exact Project Design statement, p. 65 / PDF p. 72:**

> Each of the seven ICD-10 blocks represented in the historical dataset will undergo data-quality assessment and Prophet–XGBoost modeling using its available monthly observations.

> The five blocks with the highest projected totals will be identified as the Projected Top Five.

**Table 24, p. 119 / PDF p. 126, test case 9:** input “Select an ineligible block in Forecasting”; expected result “No forecast is generated and a descriptive-only notice is shown”. Test case 10 expects both a hybrid forecast and RMSE/MAE/MASE. Test case 14, p. 120 / PDF p. 127, expects “A warning or error message is shown instead of a chart” for “a fitting warning or a failed forecast”.

**Explicit:** attempt all seven, rank twelve-month totals among forecastable blocks, retain failures. The source does not define whether an unavailable evaluation makes an otherwise successful forecast ineligible. The older ineligible-block cases and warnings-instead-of-chart wording conflict with the all-seven approach and with the existing distinction between warnings, evaluation failure and forecast failure.

**Code:** `evaluate_prototype` can return `evaluation_unavailable`; `PrototypeWorkflow` still attempts the future fit. Forecast/ranking services retain completed compatible hybrid outputs even if their evaluation is unavailable; failed hybrids are excluded; fewer than five successes yields Top Five unavailable. This does not establish an adviser-approved final acceptance rule.

**Status: Documented but Conflicting. Minimum correction:** retain seven attempts and distinguish forecast success, evaluation availability and ranking eligibility. Clarify only the unresolved eligibility/warning rule and revise stale test cases. Do not introduce a coverage threshold to remove candidates before attempting them, and do not fabricate scores when evaluation is unavailable.

### Only remaining researcher/adviser decisions

These are **specific unresolved conflicts or choices**, not ten blank methodology topics. No approval is recorded by this reconciliation. The D01-D10 sections above record the documentation status and detailed evidence for each item; they are not an approval ballot.

| Reference | Decision/clarification still required | Already documented; do not reopen |
|---|---|---|
| D07 | Confirm Table 9/note versus the contradictory two-block/2025-validation prose; resolve A80 initial training versus refit and a feasible validation procedure. Clarify the B85 25–36-month test leads against the twelve-month horizon claim, selection/refit sequence and whether historical test results informed model selection. | Seven block-specific test and validation years exist; all their target months are observed. |
| D01 | Confirm whether the finalization capture intentionally amends the manuscript's fitted-residual method. If not, retain fitted residuals and document partition isolation. | Figure 43 specifies actual minus fitted; no automatic switch to rolling-origin residuals. |
| D02/D03 | Specify the complete lag list, usable-row requirement and missing-feature/recursive long-gap policy; resolve A80 feasibility without validation leakage. | Residual lags, annual spacing, actual dates, no historical imputation and valid zeros. |
| D04/D05 | Supply original final parameter/tuning records, or approve only their missing reproducible numerical/selection specification; clarify whether any actual holiday/event inputs belong to the study. | Additive piecewise-linear/Fourier Prophet plus regularized XGBoost residual trees. |
| D06 | Adjudicate unsupported prototype shrinkage/clipping versus manuscript addition; specify floor order. | Base plus residual correction and nonnegative forecasts. |
| D08 | Specify numeric seasonal lag, eligible calendar pairs and undefined-denominator/pooled-missing-metric behavior, with training versus refit phase named. | MAE/RMSE/MASE, seasonal-naive scaling, and Table 19's aggregation formula. |
| D09 | Confirm point-only scope if a final interval-scope statement is required; any requested interval method is an additional amendment. | No interval procedure or calibrated coverage claim is documented. |
| D10 | Decide successful-but-unevaluated forecast/ranking treatment and reconcile ineligible-block/warning test cases. | Attempt seven blocks, rank compatible twelve-month totals, preserve actual failures. |

**Implementation/documentation work that does not constitute a new research design:** produce partition/date manifests from the resolved table; distinguish validation training from refit; prevent held-out values entering fits/features/scales; log settings and dataset hashes; show valid null metrics; correct graph captions/labels and stale two-block/count wording; distinguish 480 source observations from the 840-row canonical calendar representation. These steps cannot replace approval of the specific unresolved policies above.

### Verification and evidence

Fresh checks: extracted all 160 PDF pages; visually checked Table 9, MASE Formula 3 and Figures 43–44 and the sparse-block evaluation plots; compared canonical CSV/XLSX values, dates, statuses and zeros; audited all 70 block-years and every Table 9 year; executed the existing split/MASE bookkeeping on actual canonical observations without fitting models. Full algorithm/browser suites were not rerun for documentation-only changes. Historical model scores in the manuscript were not reproduced, validated or claimed as current results.

Source evidence remains in the original manuscript, canonical CSV/XLSX, active forecasting code and the reconciliation tables above. Generated extraction, audit and duplicate report files were removed on 14 December 2026 at the user's request. The verification described above is dated reconciliation evidence, not a new model execution.

### Approval record and return format

Return only resolved items from the remaining-decision table: **reference; exact clarification/amendment; supporting manuscript/configuration record; researcher/adviser and date; remaining conditions**. Documentation status is not approval status. A direction to continue does not approve unspecified parameter values or a new algorithm.

### Next phase: operational acceptance and methodology review

First resolve D07's conflicts together with D01 source precedence and D02's short-history feasibility. Recover original tuning records before proposing new settings. Then implement the documented design plus expressly approved corrections in a separately authorized code task, followed by partition-isolation checks and real-data evaluation. No model code or PDF was edited, no methodology was approved and no commit/push/deployment was made here. Cloud staging/MFA recovery remain a separate operational workstream in [the deployment runbook](docs/SUPABASE_MIGRATION.md#two-factor-rollout-preparation--13-december-2026); they do not decide these research questions.

## Track B — proposed Chapter 3 methodology resolution

**Request dated:** 13 December 2026. **Prepared:** 14 December 2026, Asia/Manila. **Proposal:** `TRACK-B-20261214-v1`. **Status: PROPOSED — NOT APPROVED — NOT IMPLEMENTED — NO MODELS FITTED.** This package supplies the ten requested deliverables and eight grouped approval decisions. The user's request authorizes preparation of chronological out-of-sample residuals and candidate comparisons; it does not approve replacing the manuscript's fitted-residual method or changing production settings.

### Track B deliverables and source boundary

The complete methodology proposal is retained below in this existing document. Duplicate generated packages were removed on 14 December 2026 at the user's request; the full proposal and amendment text are also supplied in the conversation. No separate downloadable manifest, score ledger or tracked Word file is retained. The source PDF is unchanged.

| Deliverable | Location in this document |
|---|---|
| Corrected Table 9 and seven-block evaluation manifest | D07 table and date rules below |
| Chapter 3 amendment rationale | Manuscript reconciliation above and proposed replacement specifications below; full redline supplied in the conversation |
| D01-D10 register | Decision-register table below |
| Parameter selection and correction comparison | D04-D06 below |
| Residual/evaluation procedure and MASE | D01-D03, D07 and D08 below |
| Technical feasibility | Seven-block feasibility table below |
| Researcher/adviser approval record | Eight-item approval table below; every item remains Proposed |
| Acceptance and reproducibility | Numbered acceptance criteria below |

The source is `BRPM_Chapter1-5.pdf`, especially printed pp. 63–64, 79, 85, 108 and 113–120 (PDF page = printed page + 7). The December 13 reconciliation above retains exact manuscript quotations and contradictions. Canonical input is the root CSV/XLSX with 840 calendar rows, 480 observed counts including 82 zeros, and 360 unknowns. The canonical CSV SHA-256 is `bcac03c6cb814a5a06bf5dc3a683ca0916afc5fde23f735b5a7df831b5ba89cb`; the manuscript SHA-256 is `bcf3b2ee4b383d2e77ad294a6d4e77f916584976cbe3a1db3c33516c7bc27fc9`. All seven blocks remain in descriptive analysis, forecast attempts, evaluation records and the failure inventory.

**Evidence limitation:** these historical test years and their reported results have already been inspected in the manuscript and previous prototype work. They can be held out from the new computational search, but cannot honestly be called newly blind or prospectively untouched. Label results retrospective locked-holdout evaluation. No test predictions or test scores were generated for this proposal. Counts, dates and training-only pair diagnostics establish feasibility, not accuracy. Final superiority requires execution evidence, and any later genuinely prospective validation requires new observed data rather than relabeling these years.

### D07 proposal — corrected Table 9 and chronological evaluation

Adopt Table 9's note: initial training uses earlier reported years; validation is the penultimate reported year; testing is the last reported year. Correct A80's initial training to 2023 only; list training-plus-validation refit separately. This is a **proposed adjudication** of conflicting manuscript text. Do not move A80's test year, reuse its validation observations in the initial fit, or turn missing B85 years into targets.

All ranges below are inclusive **monthly labels**; `YYYY-MM` means that month's first-of-month data timestamp. Every validation/test range is January 1 through December 1 of the displayed year, representing twelve complete calendar months. The observed-year inventory above and the inclusive ranges define the observed and unknown training months. Forecast issue dates are the preceding month end, under an explicit retrospective assumption that that month's observations are available then; reporting delays and historical data vintages are unavailable, so operational real-time availability is not established.

| Block | Initial training range | Observed / elapsed months | Validation range; observed | Refit through; observed | Test range; observed | Test data leads |
|---|---|---|---|---|---|---|
| A00–A09 | 2016-01–2023-12 | 72 / 96 | 2024-01–2024-12; 12 | 2024-12; 84 | 2025-01–2025-12; 12 | 1–12 |
| B00–B09 | 2016-01–2023-12 | 72 / 96 | 2024-01–2024-12; 12 | 2024-12; 84 | 2025-01–2025-12; 12 | 1–12 |
| B25–B34 | 2017-01–2023-12 | 60 / 84 | 2024-01–2024-12; 12 | 2024-12; 72 | 2025-01–2025-12; 12 | 1–12 |
| A15–A19 | 2016-01–2023-12 | 48 / 96 | 2024-01–2024-12; 12 | 2024-12; 60 | 2025-01–2025-12; 12 | 1–12 |
| B85–B89 | 2016-01–2017-12 | 24 / 24 | 2018-01–2018-12; 12 | 2018-12; 36 | 2021-01–2021-12; 12 | **25–36** |
| B90–B94 | 2016-01–2017-12 | 24 / 24 | 2018-01–2018-12; 12 | 2018-12; 36 | 2019-01–2019-12; 12 | 1–12 |
| A80–A89 | **2023-01–2023-12** | **12 / 12** | 2024-01–2024-12; 12 | 2024-12; 24 | 2025-01–2025-12; 12 | 1–12 |

Refit starts at each row's initial training start. Unknown 2020/2022 months remain unknown. A15 additionally lacks 2017/2018; B85 lacks 2019/2020 before testing. Test issue dates are 2024-12-31 for the five 2025 tests, 2018-12-31 for B90 and 2020-12-31 for B85. For B85, last observed training month is December 2018: twelve issue-relative targets coexist with a 24-month unobserved bridge and 25–36-month data-relative leads. **Keep B85's 2021 test as a separately labeled long-gap diagnostic, not evidence of performance at leads 1–12 after a fresh observation.** No alternative twelve-month final test follows its 2018 refit in the data. This separates evaluation tasks; it does not remove the block from modeling or rankings.

Use **one prespecified fixed-origin twelve-month validation path per block**, not twelve fits updated with actual validation counts. Both models receive identical permitted observations and scored targets. All validation months are concealed from fitting/features/recursive state until the full twelve predictions have been produced. Score validation, select candidates by D04–D06, freeze the record, recompute chronological residuals within the refit partition, fit final components, then generate the entire test path without updates from test actuals. Only then join actual test values for metrics. Subsequent full-history future forecasting is a separate phase, with no retroactive changes to locked test results. No expanding test-year updates are mixed with the fixed-origin evaluation.

### D01 proposal — expanding-window out-of-sample residual protocol

This is an explicit proposed amendment to Figure 43's **Actual − Fitted** method. Use `e(t) = y(t) − p(t | cutoff=t−1 month, candidate P)` where p is the **raw, unfloored** Prophet prediction from a separate historical fit. Do not use fitted estimates as error labels.

1. For each block, allowed partition and **fixed candidate P**, traverse actual month-start targets t chronologically. The origin is the end of the previous calendar month. Use every observed source month at or before that origin; never compress the calendar.
2. Proposed initial fitting requirement: **at least 24 observed months and an elapsed history span of at least 24 calendar months**, counted from the first observation through the origin. This is a proposed initialization rule for an annual model, not proof of sufficient statistical power or an academic block-eligibility threshold. Record the unmet condition for each origin; do not invent its error.
3. For the one-step error library, also require an observed count in the immediately preceding month. An observed target immediately after an unreported gap is logged `unobserved_origin_month`; it does not become a one-step label from years-old information. The next observed target may qualify once its previous month's actual count belongs to the permitted history. Unknown targets have no labels.
4. Refit Prophet from scratch at **each eligible monthly origin** using the same candidate settings. No warm start, window shortening or parameter re-selection at an origin. Predict only t, then record the error when the allowed partition contains its actual. These are one-step error labels, not direct twelve-horizon labels.
5. Each row records dataset/configuration hashes, block/partition, candidate ID, origin date and month label, last observed month, first/last fit month, fit count, target timestamp, horizon=1, raw prediction, observed count, error, seed/version, fit status, warning/error and elapsed time. Actual production records must add prediction/error values; this task's feasibility ledger contains no invented predictions.
6. A failed/nonfinite/timeout historical fit yields a missing error for that target and a recorded reason. No mean, zero, fitted residual or alternate model fills it. Other origins continue. A resource interruption stops the candidate as incomplete; it is not silently scored from fewer targets. Exact failures may be retried only under the same settings after a documented infrastructure repair, with both attempts retained.
7. Residual libraries are built separately for each candidate and partition. They may be cached only by dataset hash, allowed-date manifest, candidate, version and seed. Validation/test target counts cannot influence a library whose partition ends earlier. Freeze all candidate values before residual generation. Candidate-wise predictions exclude their targets; the final configuration is selected later on validation, so do not claim that the selected configuration was itself chosen online at every historical origin.

For final testing, regenerate the chosen candidate's library using only initial training plus validation. Validation outcomes are now allowed training data because selection has ended; test outcomes remain inaccessible. Future forecasts may use all observed history **after** locked test evaluation, but their artifacts must never replace earlier fold predictions or errors. The algorithm is unchanged until explicit approval and a separate implementation task.

### D02/D03 proposal — features, unknown values and recursion

**Exact candidate feature vector:** `[e(t−1), e(t−2), …, e(t−12)]` in that order, using calendar offsets. **No calendar indicators, month sine/cosine, target lags, weather, holidays or other added covariates** enter XGBoost in this proposal. Optional calendar features are explicitly disabled; adding them would require an amendment and a new predeclared search.

Use NaN for missing or failed-origin error values. Retain a training row only if its own target error is finite and at least one of its twelve prior error features is available. Retain partial vectors; do not fill unknowns, borrow the next observation or substitute a row-position lag. Proposed minimum is **12 usable residual rows** for fitting XGBoost, rather than the prototype's five. This sets a declared minimum training sample for the candidate procedure; it is not a universal adequacy theorem. Its effect is shown below and must be approved explicitly. Failed origins can reduce the counts further. No threshold is tuned to force a block to pass.

For a future path, fit Prophet once on the allowed history. Start residual state with the allowed chronological error library. Recursively predict one residual at each calendar month after the last observed source month, through the requested final target; append the **raw predicted residual**, not the weighted/floored hybrid error, to model-only state. Supply historical missing error lags as NaN. If all twelve features are unavailable at a prediction step, stop that hybrid path with `residual_state_unavailable`; do not use a constant substitute. Any nonfinite/failed step invalidates a complete-path hybrid outcome and prevents ranking that run.

Bridge **trailing** unreported months with model-only residual predictions; do not backfill historical interior gaps, create residual target labels for them or alter canonical observations. Weight alpha is applied only during combination, never to the recursive state; therefore direct/shrinkage candidates compare identical raw component paths. Freeze all components throughout the scored twelve-month path; no actual validation/test errors enter its recursion.

For the common future window 2026-01–2026-12, the issue date is 2025-12-31. B85's latest observation is 2021-12: 48 bridge months and data leads 49–60. B90's latest observation is 2019-12: 72 bridge months and data leads 73–84. Other blocks have no trailing bridge. No invented freshness exclusion is imposed; every block is attempted and these extrapolation distances must be prominent. There is **no validated accuracy claim** for these long leads. The proposal makes no additional arbitrary gap-length cutoff; execution failure/resource limits are reported explicitly.

### D04/D05 proposal — original evidence and bounded search

**Located:** [original script](archive/model_development/icd10_prophet_xgboost_tuning.py), hash `e5574f43dee1f96dbc9b1d12b6dd0b5cfd021b33facc4e24795d079c6698c41b`, matching [provenance](archive/model_development/provenance.json). Read as text only. `get_fixed_split` (line 209) has no validation stage; `_synthetic_ds` (236) replaces actual dates with contiguous dates from 2000; `fit_prophet_xgboost` (279) uses fitted residuals, fixed depth 6/rate .3/1000 trees, clipping ±1 and weight .1, and silent base fallback; `main` (332) calculates MASE from the entire block, including its held-out observations. It is incompatible with the proposed chronological/calendar-pair evaluation. Its filename is not evidence that a grid search occurred.

No compatible trial-by-trial validation record was found in the model-development archive, inspected reconciliation/program-listing evidence, matching Downloads filenames or the inspected project-history ZIP index. The original script's expected input `antipolo_top5_icd10_monthly.csv` and expected tuning-results JSON were not located in those searches. Historical manuscript result tables and prior prototype verification do not establish the new procedure's parameter selection. Do not execute archived code or reuse those scores as current selection evidence.

**Proposed bounded per-block search, all values subject to approval:** six Prophet candidates × eight XGBoost candidates × two correction weights = **96 hybrid configurations**, plus six standalone Prophet candidates. One complete twelve-month validation path per configuration. No final-test metric influences candidate generation, feature rules, thresholds, ranking, tie-breaking or retries.

| Component | Fixed settings | Search values |
|---|---|---|
| Prophet | linear growth; additive; yearly Fourier order **3**; weekly/daily off; 10 changepoints, range .8; no holidays/external regressors; uncertainty_samples=0; mcmc_samples=0; absmax scaling | changepoint_prior_scale **.01, .05, .1** × seasonality_prior_scale **1, 10** |
| XGBoost | gbtree; reg:squarederror; CPU hist; max_bin=256; min_child_weight=1; gamma=0; subsample/column samples=1; reg_alpha=0; reg_lambda=1; base_score=0; depthwise; seed12345; one thread | max_depth **2, 3** × learning_rate **.03, .1** × n_estimators **100, 300** |
| Combination | no residual clipping; final hybrid zero floor; no training-target flooring | alpha **1.0 (direct), 0.5 (shrinkage)** |

These are bounded, lower-complexity research proposals, not empirically optimal settings. Ninety-six candidates evaluated on only twelve validation targets can still overfit that validation period; freezing the grid does not eliminate selection uncertainty. Do not expand it after seeing results or claim an optimal configuration. Two-year initialization, Fourier order 3, shallow trees, sample minima and shrinkage .5 require approval and are not supplied by the cited documentation. Reproducibility-only Prophet fields include inactive interval width .8 and holiday prior10. Candidate IDs follow ascending nested grid order: P01-P06 by changepoint prior then seasonality prior; X01-X08 by depth, learning rate, then tree count. Fixed XGBoost max_delta_step is 0. No extra implicit grid dimensions or early stopping. Use installed Prophet1.5.0 and XGBoost3.4.1 as the proposed reference environment, plus a locked package/compiler manifest; changing versions invalidates cached fits and requires documented re-verification.

Proposed optimizer controls: Prophet CMDSTANPY, seed12345, LBFGS, maximum10000 iterations, 180-second fit timeout and **Newton fallback disabled**; CPU/thread limits1. Optimization failures remain failures. Do not reuse the current short web-worker batch deadline for a full research search: persist a resumable ledger and bound work by the fixed candidate/origin count. Any resource interruption leaves pending candidates **incomplete**, so selection is blocked until they complete or have explicit terminal failures; no selection from an accidentally truncated search.

**Execution/selection order:** generate each fixed P candidate's training-only historical error library; train the eight X candidates on that library; produce raw twelve-step validation paths and compare both alphas. Standalone Prophet is evaluated for all six P candidates. Caching permits at most six historical error libraries and 48 XGBoost fits per block for validation; weights reuse paths. Historical origin failures are logged and may leave a candidate without enough rows. A candidate with any failed/nonfinite scored month has no complete-path validation score and cannot win. Do not average only its successful months.

Choose the hybrid independently per block by **lowest twelve-target validation MAE**. Tie if absolute MAE difference ≤1e−9 consultation; resolve by lower validation RMSE, then lower depth, fewer trees, lower learning rate, alpha1 before alpha.5, then ascending P/X ID. RMSE ties use the same absolute tolerance. MASE is reported when defined, but never used to discard otherwise scoreable candidates or resolve ties. Choose the standalone Prophet comparator by validation MAE, then RMSE, then ascending P ID; this avoids comparing a tuned hybrid only against an intentionally weaker baseline. Also retain the hybrid's own Prophet component for an explicitly labeled matched-component comparison.

If no hybrid candidate can be validated, record `selection_unavailable` and its reasons. For a separate full-history forecast attempt, use the **predeclared untuned reference P03/X01/alpha1** (changepoint prior .05, seasonality prior1; depth2, learning rate .03,100 trees). If standalone validation is unavailable, use P03 as its untuned reference. This is a disclosed research fallback in **parameter selection**, never replacement of a failed hybrid with another model. It has not been selected using test data. A reference-config historical test may run only if component prerequisites are met; mark it untuned. If those fail, evaluation is unavailable. After locking each configuration, test once; no post-test winner substitution.

The proposed search enumerates 714 = 7 x (96 + 6) configurations. None has been executed or scored; their status remains `NOT_RUN`. The duplicate generated score register was removed during cleanup. A future execution must add run ID, component/origin ledger references, data/config hashes, target-level predictions, paired errors, training pair scale, counts, failure details, warnings, timing, selected flag and freeze timestamp. Never replace a failure with a fictitious zero metric.

### D06 proposal — direct correction versus shrinkage

Compare `hybrid_alpha(t) = max(0, raw_Prophet(t) + alpha × raw_XGBoost_error(t))` for alpha1 and alpha.5. Do not floor Prophet before the addition; a negative base can be corrected upward. The standalone comparator is `max(0, raw_Prophet(t))`. Do not clip the correction at ±1 or retain the prototype weight .1. Preserve raw components and unrounded final values; round only for display. This is a proposed formula, not an edit to `pipeline.combine_forecast`.

For each P/X pair, tabulate both validation MAE/RMSE/defined MASE, twelve target-level errors, correction range, count of zero-floored months, and `MAE(alpha1) − MAE(alpha.5)`; positive means shrinkage did better in that validation path. Selection follows the joint predeclared rule above, with alpha1 winning a numerical tie after the model-complexity tie rules. Include all candidate failures. Do not infer significance from twelve observations, choose a weight from test outcomes, add unlisted weights or claim improvement before execution. If no validation comparison is possible, retain alpha1 only under the untuned-reference policy, not as a demonstrated winner.

### D08 proposal — calendar-pair MASE

For each block and each evaluation fold, let T be that fold's **allowed fit/refit observation set**, before the scored path. Set seasonal lag **m=12 calendar months**. Let `P_T = {(t,t−12): both timestamps are observed in T}`. An explicit zero is observed; an unknown or predicted bridge value is not. Require **at least 12 valid pairs** and a finite strictly positive scale:

`scale_T = sum(|y(t) − y(t−12)| for pairs in P_T) / |P_T|`

`MASE = [sum(|y(t) − forecast(t)| over scored targets) / n_scored] / scale_T`.

Use the initial training window for validation scale and the frozen training-plus-validation refit window for test scale. Use the same scale and target months for both models. Never count test observations in the test denominator; do not use consecutive row positions across gaps. Log pair timestamps, count, scale and reason when undefined. The minimum12 is a proposed conservative reporting rule, not a standard universal cutoff. If too few pairs, a zero scale or a nonfinite scale occurs, output null MASE with `insufficient_pairs`, `zero_scale` or `nonfinite_scale`; preserve valid MAE/RMSE. No fallback to lag1, denominator1 or another block's scale.

| Block | Validation-training pair count / scale | Test-refit pair count / scale |
|---|---|---|
| A00–A09 | 36 / 7.027778 | 48 / 11.375000 |
| B00–B09 | 36 / 2.361111 | 48 / 4.375000 |
| B25–B34 | 24 / 2.791667 | 36 / 11.583333 |
| A15–A19 | **0 / undefined** | 12 / 6.000000 |
| B85–B89 | 12 / 15.000000 | 24 / 8.958333 |
| B90–B94 | 12 / 18.916667 | 24 / 16.000000 |
| A80–A89 | **0 / undefined** | 12 / 43.166667 |

These are training-pair calculations only, not model performance. A defined denominator does not establish that a hybrid can be fitted. A15 validation can still use MAE for selection despite undefined MASE.

**Aggregation:** preserve Table19's equal-block mean MAE, square root of mean squared block RMSE, and mean block MASE, but explicitly name the population. Primary paired aggregates use the common set of blocks with complete twelve-target Prophet and hybrid tests at data leads1–12. Report block IDs, K/7, dates and failure counts. B85's long-gap diagnostic is separate. For MASE use the common paired subset with defined scales, report its own K and do not fill nulls. Do not compare model averages from different block sets, weight by disease volume, label a partial aggregate “all seven,” or claim the old Table19 values were reproduced. Display per-block metrics even where a paired aggregate is unavailable. If K=0 the aggregate is null. Report metric-specific coverage and baseline-only results separately.

### D09 proposal — point forecasts only

Proposed manuscript statement: “The study reports monthly point forecasts from Prophet and the Prophet–XGBoost hybrid. It does not estimate calibrated prediction intervals for the hybrid. Charts, tables and reports therefore provide no confidence or coverage claim for the forecast trajectory. The absence of intervals is a limitation; historical evaluation summarizes observed prediction errors and does not quantify every source of future uncertainty.” Retain uncertainty_samples0, no bands, and no invented confidence percentage. This is a scope statement for approval, not evidence that forecasts are certain.

### D10 proposal — separate forecast, evaluation and selection outcomes

| Dimension | Proposed states / meanings |
|---|---|
| Forecast | `queued`, `running`, `completed`, `unavailable`, `failed`, `cancelled`, `interrupted`; completed requires twelve finite hybrid targets, both components and retained lineage; unavailable records unmet component prerequisites; no base-only result is renamed hybrid |
| Evaluation | `not_run`, `running`, `completed_primary`, `completed_long_gap`, `unavailable`, `failed`; evaluated models and metric-specific availability recorded separately |
| Parameter selection | `validated_selected`, `reference_untuned`, `selection_unavailable`; immutable candidate/freeze reference attached |
| Ranking eligibility | completed compatible hybrid only; independent of a successful evaluation if this proposal is approved; otherwise false with reason |

Attempt all seven blocks. A failed/unavailable hybrid contributes no fabricated forecast or total. Completed but unevaluated forecasts may be retained and ranked **only under explicit approval of this policy**, with the exact warning **“Accuracy not evaluated for this forecast; use with caution.”** If only long-gap evaluation exists, say **“No evaluation at data leads 1–12; available evaluation uses a longer gap.”** A reference configuration adds **“Parameters were not selected by validation for this block.”** Always display last observed month, issue date, target window, observed-history age and bridge length. A historical twelve-step evaluation does not validate a future 60- or 84-month data-relative extrapolation; record this mismatch separately.

Compatible means same dataset signature, proposal/model version, batch, issue date and twelve target dates; independently selected per-block configurations are allowed but must belong to the same frozen selection protocol. Rank the sum of twelve unrounded nonnegative monthly values; ties sort by ICD-10 code. If fewer than five completed compatible hybrids exist, show the available ranking and mark Projected Top Five unavailable rather than fabricating five. Evaluation warnings persist in UI/exports; evaluation failure alone does not remove an actually completed hybrid under the proposed rule.

### Seven-block technical feasibility under this proposal

Counts below are **upper bounds**, assuming every eligible historical Prophet fit succeeds. They were calculated from dates and observation states, not fitted predictions. “Possible” means declared structural requirements can be met, not proven model success, accuracy or research readiness. Every block must still receive an attempt/status; insufficient rows are a component outcome, not an academic coverage exclusion.

| Block | Usable residual rows: validation / test refit / full history | Hybrid validation | Hybrid historical test | Full-history 2026 hybrid attempt |
|---|---|---|---|---|
| A00–A09 | 43 / 55 / 67 | Structurally possible | Primary twelve-month, possible | Possible; no bridge |
| B00–B09 | 43 / 55 / 67 | Structurally possible | Primary twelve-month, possible | Possible; no bridge |
| B25–B34 | 31 / 43 / 55 | Structurally possible | Primary twelve-month, possible | Possible; no bridge |
| A15–A19 | 20 / 32 / 44 | Possible; MASE undefined | Primary twelve-month, possible | Possible; no bridge |
| B85–B89 | 0 / 11 / 21 | No residual training rows | Below12 rows; also long-gap scope | Possible under untuned reference; 48-month bridge |
| B90–B94 | 0 / 11 / 23 | No residual training rows | Below12 rows despite observed twelve-month targets | Possible under untuned reference; 72-month bridge |
| A80–A89 | 0 / 0 / 11 | Below initial-history requirement | No chronological residual labels before 2025 | Below12 usable rows; do not force success |

The standalone Prophet comparator meets proposed initial fitting requirements for all validation partitions except A80; its A80 final test has 24 observed training months and may be attempted with untuned P03. Standalone success is never reported as hybrid success. B85's standalone 2021 test is a long-gap diagnostic. The data permit twelve observed test targets for all seven, but the proposed **hybrid** protocol supports structurally feasible primary validation/test evaluation for at most four. Actual fitting failures could reduce that number. Do not lower the minima after observing test errors or silently use fitted residuals to recover rows. If the adviser rejects these proposed minima or lag policy, issue a versioned amendment and recompute this manifest before any search.

### D01–D10 decision register — all proposed

| ID | Exact proposed resolution | Approval group |
|---|---|---|
| D01 | Expanding candidate-wise one-step raw Prophet errors; ≥24 observed and ≥24 elapsed months; previous month observed; monthly refits; missing failed-origin labels; partition isolation | B02 |
| D02 | Calendar error lags1–12 only; no optional covariates; partially missing rows allowed; all-missing rows skipped; ≥12 usable residual rows | B03 |
| D03 | Canonical unknowns unchanged; native NaN; raw predicted-error recursion; explicit trailing bridges; all-missing prediction state fails; no arbitrary history-coverage exclusion | B03 |
| D04 | Six exact Prophet candidates, fixed structure/optimizer/version; per-block validation-only selection; no holidays; untuned P03 when selection unavailable | B04 |
| D05 | Eight exact XGBoost candidates; 96 joint hybrid variants with D04/D06; no early stopping; MAE/RMSE/complexity ties; untuned X01 reference | B04 |
| D06 | Alpha1 versus .5, no clipping, max(0, raw base + alpha×raw correction); separately floored standalone baseline; validation-only comparison | B05 |
| D07 | Corrected Table9 with A80 training2023 only; one fixed-origin validation year; freeze/refit/test; B85 long-gap diagnostic separate; retrospective holdout limitation | B01 |
| D08 | m12 calendar pairs; ≥12 pairs; positive finite mean absolute difference; phase-local scale; null undefined; common paired equal-block aggregates | B06 |
| D09 | Point-only forecasts; no hybrid intervals or coverage claims | B07 |
| D10 | Independent forecast/evaluation/selection states; completed unevaluated hybrid ranking with exact warnings; no failed-run substitution | B08 |

### Researcher/adviser approval record — only decisions still remaining

The proposal supplies exact specifications; the remaining action is to **approve, revise or reject these eight groups**, not fill ten blank methods. Every status below is **Proposed**, reviewer/date empty. An approval must reference `TRACK-B-20261214-v1`, dataset hash and any explicit exceptions. “Prepare” or “proceed with reconciliation” is not academic approval. Code implementation remains separate.

| Record | Exact remaining decision | Consequence needing explicit acceptance |
|---|---|---|
| B01 — D07 | Adopt corrected Table9, A80's 2023 initial training, freeze/refit chronology and B85's separate long-gap test; accept retrospective rather than newly blind evaluation | Cannot claim seven successful primary twelve-month hybrid evaluations; preserve unavailable outcomes and separate scopes |
| B02 — D01 | Amend fitted residuals to the specified expanding-window OOS protocol with24-month initialization and fresh previous-month origin | Reduces usable errors; historical manuscript figures/results require regeneration after implementation |
| B03 — D02/D03 | Approve lags1–12, no optional features,12 usable rows, missing-state rules and disclosed long-gap recursion | A80 full-history hybrid cannot meet the proposed row minimum; B85/B90 future leads far exceed their recent observed history |
| B04 — D04/D05 | Approve the exact6×8 bounded search, metric/tie rules, optimizer controls and untuned-reference policy | No original tuning evidence validates these proposed candidates; all selection scores remain unexecuted |
| B05 — D06 | Approve direct versus .5 shrinkage and the final-only hybrid zero floor, without prototype clipping | Operational formula must change only after approval; no winner is selected now |
| B06 — D08 | Approve twelve-calendar-month pairs,12-pair minimum, null rules and paired scope-aware aggregation | A15/A80 validation MASE is undefined; an aggregate may cover fewer blocks and must state its denominator |
| B07 — D09 | Approve the point-only limitation statement | No calibrated hybrid uncertainty bands or confidence claims |
| B08 — D10 | Approve retaining/ranking completed unevaluated or untuned hybrids with warnings and compatible contexts | Forecast availability and ranking do not establish evaluated accuracy, especially for stale histories |

### Implementation acceptance criteria and reproducibility plan

These are future verification requirements, **not tests claimed to have passed now**:

1. Freeze approved protocol ID, dataset and manuscript hashes, all seven date manifests, candidate JSON, package/compiler lock and source commit before selection. The archived script is never imported. Keep mutable environments/secrets outside artifacts.
2. For each origin prove `max(training timestamp) ≤ origin month < target month`; record previous-month presence and24-history/span requirements. Mutating a target/later observation must not change the fit/prediction used for that target under fixed candidate settings. Assert no actual validation/test values appear in recursive feature state.
3. Mutating validation outcomes cannot change any fixed candidate's initial-training fit/error library; it may change selection. Mutating test outcomes cannot change grids, selected IDs, training/refit errors, denominator or pre-test forecast paths. Cache keys must include partition/config/version hashes; no full-series residual cache can enter an earlier fold.
4. Verify A80 split disjointness, all seven date counts, explicit zeros, untouched unknowns, leap-year month arithmetic, B85 data leads25–36 and B85/B90 future bridge lengths48/72. A failed origin remains missing and reduces available feature rows. All-missing lag prediction fails explicitly.
5. Verify signed raw errors/corrections, alpha-specific final flooring with negative-base examples, no intermediate clipping/flooring of residuals, identical recursion across alphas, and exact unrounded monthly totals. Never rename standalone Prophet fallback as hybrid.
6. Execute and persist every candidate or terminal failure; selection cannot run while candidates are pending/interrupted. Verify MAE/RMSE/tie determinism and no final-test callback during search. Preserve every retry and candidate-level twelve-target completeness. Historical score tables are not substituted for the new ledger.
7. Hand-check MASE with known zeros, missing-calendar pairs, fewer12 pairs, zero denominator and no pairs. Validate the A15 zero-pair case; both models use the identical fold scale. Verify paired aggregation identities, K/block sets, nulls and separate long-gap scope.
8. Verify independent statuses, exact unevaluated/reference/long-lead warnings in results and exports, failed/unavailable attempts for all seven, no ranking with incomplete monthly paths, compatible batch context and Top Five unavailable when fewer than five succeed.
9. After approvals and code changes, run relevant isolated unit/integration checks and real-data experiments in a research output directory; save model configurations, all origins/errors/lag masks, raw/base/correction/final values, target errors, training-pair lists, failures/timing and selected-candidate freeze record. Run the locked experiment twice with the same environment/seed, comparing statuses exactly and numeric arrays at rtol1e−6/atol1e−8; investigate deviations rather than claiming bitwise cross-platform determinism. Then regenerate figures/tables and source listings.
10. Keep training, validation, test and future-refit artifacts distinct. Any change after test inspection creates a new exploratory protocol version; the same test cannot be marketed as a fresh confirmation. No database/deployment change is part of Track B.

### Rationale and current verification boundary

Earlier-only historical fits and explicit cutoffs follow the documented forecasting-evaluation structure; the proposed numerical limits are study choices for approval, not requirements imposed by Prophet. [Prophet diagnostics](https://meta.github.io/prophet/docs/diagnostics.html). Predictions retain monthly timestamps rather than manufacturing daily targets. [Prophet monthly-data guidance](https://meta.github.io/prophet/docs/non-daily_data.html#monthly-data). The XGBoost settings use documented regression/tree controls; their values are proposed, not sourced performance guarantees. [XGBoost parameters](https://xgboost.readthedocs.io/en/stable/parameter.html). Seasonal scaling and separation of fitted residuals from forecast errors follow the standard definitions; the available-pair/minimum-pair rules are explicit study adaptations. [Forecasting: Principles and Practice](https://otexts.com/fpp3/toolbox.html).

Fresh execution for this package is limited to file/provenance inspection, deterministic date/observation feasibility, training-only MASE-pair arithmetic, candidate enumeration, redline generation, document consistency and preservation checks. The Word amendment's ZIP/XML structure, native tracked insertions/deletions and tables were checked; visual pagination in Word was not verified because Word/LibreOffice is unavailable. No Prophet/XGBoost fit, validation score, final-test forecast, database connection, web deployment or academic approval occurred. Older engineering tests remain dated evidence, not fresh methodology acceptance.


## Track B selected specification and preparation — 14 December 2026

**Status: preparation verified; operational implementation and experiments pending academic approval metadata.** The owner's FINAL TRACK B DIRECTIVE selects v1 and authorizes preparation. It explicitly says, “Once the approval record is complete, replace the operational fitted-residual training method”. This record does not invent adviser approval or experimental results.

### Frozen identity and approval record

| Field | Recorded value |
|---|---|
| Protocol | TRACK-B-20261214-v1 |
| Selection | Owner's explicit directive; intention to proceed recorded |
| Academic approval | Pending; researcher/adviser names and approval dates not supplied |
| Approved exceptions | Not supplied; no exception has been applied |
| Required approval groups | B01–B08, exact v1; no numerical rule changed during preparation |
| Dataset SHA-256 | bcac03c6cb814a5a06bf5dc3a683ca0916afc5fde23f735b5a7df831b5ba89cb |
| Canonical specification SHA-256 | 2043cdbabbea202efcf08eadfc676e1a275acb5b7be4bb7bebea12a15f919ac7 |
| Git base revision | 6dc1aeb344fb7167884cf4b0577466539a7ac6ae |
| Prepared code state | Uncommitted working-tree changes; no new commit or deployment |
| Code/test fingerprint | c31e8a9e8eee3fbb2779be5fa8581545ff406f70df814b41936fb128883b2374 |

The specification hash is SHA-256 over UTF-8 JSON serialized with sorted keys, compact separators, ASCII escapes and no NaN. The code/test fingerprint is SHA-256 over a sorted compact JSON map of paths to raw file SHA-256 values for config.py, evaluation.py, track_b_v1.json and tests/test_hybrid_forecast.py.

The sole new maintained file is [track_b_v1.json](dashboard/monthly/forecasting/track_b_v1.json). It freezes B01–B08 parameters, grids, optimizer controls, origins, features, correction/MASE rules, statuses, ranking and tolerances. The JSON is not loaded by the operational prototype. Its pending-approval metadata is preparation provenance; actual approval must be recorded separately.

[config.py](dashboard/monthly/forecasting/config.py) provides an integrity-checked fresh snapshot, the candidate manifest and an approval-metadata checker. The checker requires the matching protocol, specification hash, dataset hash, all eight groups, named researcher/adviser reviewers, approval dates and an explicit exceptions list. It validates record completeness, not identity or authenticity. Synthetic test reviewers are test fixtures only. A future executor must invoke the checker before fitting; no Track B model executor exists yet.

[evaluation.py](dashboard/monthly/forecasting/evaluation.py) provides read-only `prepare_track_b_manifest(csv_path)`. It rejects a different canonical source and returns exact observed/unknown/zero month lists, disjoint initial partitions, the refit union, seasonal pairs, structural residual-row availability and test/future lead distances. It does not fit models, calculate prediction errors or save files.

### Seven-block preparation inventory

All execution fields remain unknown/not run. Structural unavailability below is a consequence of the selected rules, not an observed fitting failure.

| Block | Potential residual rows: initial/refit/full | Primary hybrid validation/test feasibility | Future hybrid feasibility | Actual execution |
|---|---|---|---|---|
| A00–A09 | 43 / 55 / 67 | Structurally possible | Structurally possible | NOT_RUN |
| B00–B09 | 43 / 55 / 67 | Structurally possible | Structurally possible | NOT_RUN |
| B25–B34 | 31 / 43 / 55 | Structurally possible; initial lag-12 error column unavailable | Structurally possible | NOT_RUN |
| A15–A19 | 20 / 32 / 44 | Structurally possible; initial lag-12 unavailable and validation MASE undefined | Structurally possible | NOT_RUN |
| B85–B89 | 0 / 11 / 21 | Insufficient rows; 2021 test additionally has long-gap scope | Untuned reference; 48-month bridge for 2026 | NOT_RUN |
| B90–B94 | 0 / 11 / 23 | Insufficient rows | Untuned reference; 72-month bridge for 2026 | NOT_RUN |
| A80–A89 | 0 / 0 / 11 | Insufficient chronological error history | Below twelve-row minimum | NOT_RUN |

Every observed validation/test year has twelve targets. A80 initially trains only on 2023. B85 test data leads are 25–36, with 24 intervening unknown months. Future data leads are 49–60 for B85 and 73–84 for B90 for the 2026 target window. That window is future relative to the dataset endpoint, not necessarily the execution date. Actual execution time must never be backdated to the reference origin.

### Candidate ledger and results boundary

`track_b_candidate_manifest()` reproducibly enumerates six Prophet candidates, eight XGBoost candidates and two correction weights for every block: 672 hybrid and 42 standalone Prophet records, 714 total. Every row is `NOT_RUN`; MAE, RMSE, MASE and selected flag are null. This is a planned candidate inventory, **not a completed model-selection ledger**. No generated ledger copy is saved in the repository.

Actual Prophet fits, XGBoost fits, validations, tests and future forecasts executed in this preparation: **zero**. No ranking has been calculated. No experimental figures or numerical tables were regenerated. Existing results and manuscript PDF are preserved.

### Manuscript synchronization queue

F = supported factual/editorial correction; M = approval-dependent method; R = execution/provenance-dependent result. These are queued changes, not claims that the PDF has been edited.

| Record | Printed page | Change and classification | Dependency / required evidence |
|---|---|---|---|
| C01 | 63 | Seven blocks and separate initial training/validation/refit/test; F/M | B01 and exact partition manifest |
| C02 | 64 | A80 initial 2023, refit 2023–2024; M | B01, disjoint month sets |
| C03 | 64 | B85 2021 as leads 25–36; F/M | B01, dates and scope |
| C04 | 113 | Replace fitted residual description with selected chronological errors; M | B02 and operational origin ledger |
| C05 | 114 | Figure 43 earlier-only one-step error branch; M | B02, tested code/diagram mapping |
| C06 | 115 | Exact lags, missing rules, minimum rows, qualified annual-learning claim; M/F | B03, actual feature masks |
| C07 | 115 | Remove universal 84-month and guaranteed-overfitting-prevention wording; F | Verified counts; distinguish regularization from adequacy |
| C08 | 113 | Exact Prophet configuration/search/optimizer; M | B04 and effective configuration |
| C09 | 115 | Exact XGBoost grid/selection/failure rules; M | B04 and executed candidate ledger |
| C10 | 116 | Remove guaranteed accuracy; approved formula; F/M/R | B05, formula tests and paired results |
| C11 | 116 | Figure 44 raw correction and hybrid output labels; F/M | B03/B05 and diagram verification |
| C12 | 115 | Calendar gaps and model-only recursive bridge; M | B03 and state traces |
| C13 | 79 | Calendar-pair seasonal MASE with null reasons; M | B06 and pair manifests |
| C14 | 79 | Separate training-pair/scored-target notation; F/M | B06, worked equations |
| C15 | 85 | Validation versus refit scale, low-count/zero-scale limitation; M/F | B01/B06 and denominator tests |
| C16 | 108 | Common paired aggregation populations, not automatic all-seven pooling; M/R | B06 and real comparison sets |
| C17 | 117 | Validation → freeze → refit → save test predictions → score; M | B01/B02/B04 and execution timestamps |
| C18 | 65 | Point-only uncertainty limitation; M | B07, outputs have no unsupported intervals |
| C19 | 65 | Independent attempt/fit/evaluation/forecast/ranking statuses; M | B08 and outcome inventory |
| C20 | 119 | Cases 9–10: no blanket eligibility gate or fabricated metrics; M | B03/B08 and failure-path tests |
| C21 | 120 | Nonfatal warnings distinguished from failed forecasts; M | B08 and interface/export checks |
| C22 | 101 | B85 caption 2025 conflicts with 2021; F/R | Verify originating plot before relabeling, otherwise regenerate |
| C23 | 102 | B85 hybrid caption same conflict; F/R | Original run or approved replacement evidence |
| C24 | 104 | B90 caption 2025 conflicts with 2019; F/R | Original run or approved replacement evidence |
| C25 | 105 | B90 hybrid caption same conflict; F/R | Original run or approved replacement evidence |

Additional queued corrections: Chapter 1 pp. 6/8 must distinguish seven attempts from seven evaluated models and conditional Top Five availability; p. 11 and Chapter 2 glossary p. 52 must distinguish twelve output months from longer data-relative leads. Chapter 2 pp. 24, 37, 40–42 require status-based outcomes instead of a coverage gate; p. 24 must say preceding **reported** validation year. Chapter 2 pp. 27/30 and associated diagrams must change together if chronological errors are approved. Chapter 2 p. 31 must distinguish general early-stopping capability from v1's fixed-tree procedure. Holiday capability is not an actual study input. Chapter 3 p. 114 must not equate all residuals with nonlinear epidemiological mechanisms; Table 24 case 11 needs the fewer-than-five outcome. Literature descriptions do not prove effectiveness on this dataset.

Retain Table 8's verified descriptive values. Tables 12–18 (pp. 88/91/94/97/100/103/106), Table 19 (p. 108), Tables 20–23 (pp. 109–112) and affected performance plots need original-versus-new provenance before numerical replacement. A flat curve alone does not prove fallback execution. Preserve historical comparison studies without adding new operational model families. No old result is relabeled as a result of v1.

### Verification performed in this preparation

- **21 tests passed** in `tests/test_hybrid_forecast.py`, including existing hybrid contracts and new specification integrity, missing-approval, partition, gap, source-change and feature-availability checks.
- Initial testing caught a UTF-8 hash-generation mistake, corrected before the final frozen hash above. Subsequent failures came from Windows private temporary-directory access, not model behavior.
- Successful execution used a unique OS temporary directory and an in-process test-only `Path.mkdir` wrapper mapping mode 0700 to 0777 strictly beneath that directory. No existing application ACL or deployment setting changed. Pytest cache output was disabled.
- These tests are preparation/software contracts, not real-model or academic acceptance. The operational residual method remains `in_sample`, with its existing five-row prototype minimum.
- Source hashes for the PDF/CSV/XLSX and the staged-diff hash were preserved. Existing operational function/class definitions in config.py and evaluation.py match their pre-change ASTs. All 61 local documentation links/anchors passed; git diff --check passed.
- No new dependency, commit, push, cloud connection or production run was performed. Existing staged changes were preserved.

### Next execution boundary

Obtain the required named researcher/adviser approval, dates, matching dataset/specification hashes and explicit exceptions record. Then implement the operational residual generator, complete validation search, freeze/refit/test pipeline, future forecast phase and independent statuses. Execute isolated leakage/recursion/metric/failure tests before real experiments. Preserve all real candidate outcomes and raw predictions, then reconcile numerical tables, figures, diagrams and source listings. Reproducibility requires two locked runs, exact statuses and the v1 numeric tolerances; it has not been demonstrated by preparation tests.
