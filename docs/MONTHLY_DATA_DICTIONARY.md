# Monthly canonical data

| Field | Meaning |
|---|---|
| year | Calendar year, 2016–2025 |
| month / month_number | Month name or 1–12 input; normalized calendar month |
| icd10_block | One of A00-A09, A15-A19, A80-A89, B00-B09, B25-B34, B85-B89, B90-B94 |
| icd10_description | Consistent source description |
| consultation_count | Nonnegative integer when observed, otherwise null |
| observation_status | observed, observed_zero, city_report_unavailable, outside_annual_top5 |
| source_year_available | City report available for that year |
| top5_present | Block represented in that annual source report |
| dataset_id / dataset_signature | Source dataset version and content signature |

City reports are unavailable for 2020 and 2022. Outside-Top-Five counts are unknown, not zero. Every reported annual block entry requires twelve numeric monthly observations. Duplicates, conflicting descriptions and more than five observed blocks per available annual source report are rejected.

Candidate summaries always include all seven blocks. top5_year_count, reported_month_count, observed_zero_count and coverage_summary are descriptive data-quality fields, never inclusion gates. Missing-month diagnostics preserve the calendar and exclude unavailable city-report years from the available-year list. All seven candidates enter modeling, including blocks with short or absent observations; technical failures are explicitly persisted. Chronological evaluation can return evaluation_unavailable without suppressing a successfully fitted future forecast.

That evaluation-unavailable behavior is the current prototype policy, not an approved final research rule. The manuscript documents all-seven attempts but retains conflicting ineligible-block test cases and does not specify successful-but-unevaluated ranking eligibility. Canonical null/zero and actual-date semantics are established; recursive gap handling and gapped-calendar MASE details remain incomplete. See the [manuscript-versus-code reconciliation](../THESIS_READINESS.md) for the documented choices and specific remaining decisions.

Forecast runs store model name/version, dataset ID/signature, run/group ID, calendar origin, last observation cutoff, generation time, status, evaluation, warnings, is_prototype, methodology_status and configuration snapshot/hash. Each forecast month is independently stored in forecast_values with its hybrid and Prophet baseline values. Rankings link the group, source runs and dataset signature, with twelve-month totals and ranks. Fewer than five successful blocks produces top_five_status=unavailable and an empty top_five list while retaining all valid ranks. Neither output overwrites observations.

Batch rankings retain attempted_blocks, failed_blocks and model_statuses for all seven candidates. Model version 3 isolates these outcome semantics from older runs. Configuration field min_evaluation_observations applies only to chronological evaluation; existing JSON overrides must rename the old min_observations field. Re-run forecasts to create current-version outputs.

## Report schema version 2 — 13 December 2026

Newly generated reports include `schema_version=2` and `audience` (`technical` or `nontechnical`). Stored historical reports are not rewritten. Both audiences retain the dataset signature, source/provenance, selected disease group, observations with explicit availability states, twelve-month forecast values when available, explanation, all-seven summary, projected ranking and limitations. A group's latest forecast may come from a different batch than another summary row; only the separate compatible ranking establishes a ranking context.

Technical JSON also contains `latest_model_run` and `metric_interpretation`; technical HTML presents saved evaluation/configuration details. Non-technical reports omit those fields and reduce the forecast object to values, generation/cutoff dates, total, model label, methodology/prototype status and forecast outcome. Neither audience contains a detailed Data Quality section, block coverage object, dataset warning list or source-annotation list. Availability and provenance remain because their removal would misrepresent unknown observations.

CSV remains a monthly data export for both audiences, not a formatted narrative. Its columns are `dataset_signature`, `icd10_block`, `month`, `consultation_count`, `observation_status`, `forecast_label`, `is_prototype`, `methodology_status`, `forecast_note`, `report_audience`, `schema_version`. Zero is exported as zero, unknown counts as empty cells, and unrounded forecast values remain numeric. Audience/schema columns distinguish the export; metric diagnostics belong to technical HTML/JSON. Invalid audience choices are rejected server-side.
