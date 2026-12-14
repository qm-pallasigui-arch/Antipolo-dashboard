"""Metric utilities; the evaluation split and scaling remain methodology decisions."""
import math
import pandas as pd
from .adapter import observed_frame
from .errors import ForecastComponentError


def metrics(actual, predicted, *, mase_scale=None):
    if len(actual) == 0 or len(actual) != len(predicted):
        raise ValueError('Evaluation requires matched nonempty observations.')
    errors = [a - p for a, p in zip(actual, predicted)]
    if not all(math.isfinite(e) for e in errors):
        raise ValueError('Evaluation values must be finite.')
    mae = sum(abs(e) for e in errors) / len(errors)
    return dict(mae=mae, rmse=math.sqrt(sum(e * e for e in errors) / len(errors)),
                mase=mae / mase_scale if mase_scale is not None and math.isfinite(mase_scale) and mase_scale > 0 else None)


def build_chronological_split(series, methodology_config):
    if methodology_config.evaluation_split != 'last_reported_year':
        raise ValueError('Unsupported evaluation split.')
    observed = observed_frame(series)
    if observed.empty:
        raise ForecastComponentError('xgboost_insufficient_history', 'No observations for evaluation.')
    test_year = int(observed.year.max())
    train = series.loc[series.year < test_year].copy()
    test = observed.loc[observed.year == test_year].copy()
    if len(observed_frame(train)) < methodology_config.min_evaluation_observations:
        raise ForecastComponentError('xgboost_insufficient_history', 'Insufficient pre-test history for provisional evaluation.')
    return train, test


def training_mase_scale(train, season_months):
    values = observed_frame(train).set_index('actual_timestamp').consultation_count.astype(float)
    differences = [abs(v - values.loc[previous]) for timestamp, v in values.items()
                   if (previous := timestamp - pd.DateOffset(months=season_months)) in values.index]
    scale = sum(differences) / len(differences) if differences else None
    return scale if scale is not None and scale > 0 else None


def evaluate_prototype(frame, config, forecast_components):
    """Hold out the last reported year generically; never use its values in fitting/scaling."""
    try:
        train, test = build_chronological_split(frame, config)
        output = forecast_components(train, list(test.actual_timestamp), config)
        scale = training_mase_scale(train, config.mase_season_months)
        actual = test.consultation_count.tolist()
        base = metrics(actual, output['baseline'], mase_scale=scale)
        hybrid = metrics(actual, output['hybrid'], mase_scale=scale)
        train_dates = observed_frame(train).actual_timestamp
        notes = ['Prototype comparison only. MASE uses training-only pairs at the configured calendar-month season; undefined scale yields null.']
        if config.prophet.get('yearly_seasonality') and train_dates.max() < train_dates.min() + pd.DateOffset(years=2):
            notes.append('Yearly seasonality was fitted with less than two years of calendar span; the decomposition may be unstable.')
        return dict(status='completed', is_prototype=True, methodology_status='provisional',
            split=config.evaluation_split, residual_method=config.residual_method,
            train_end=observed_frame(train).actual_timestamp.max().strftime('%Y-%m-%d'),
            test_months=[t.strftime('%Y-%m') for t in test.actual_timestamp], actual=actual,
            prophet_predictions=output['baseline'], hybrid_predictions=output['hybrid'],
            prophet=base, hybrid=hybrid, mae_improvement=base['mae'] - hybrid['mae'], mase_scale=scale,
            notes=notes)
    except ForecastComponentError as exc:
        return dict(status='evaluation_unavailable', component_status=exc.status, reason=str(exc),
                    is_prototype=True, methodology_status='provisional')


def prepare_track_b_manifest(csv_path):
    """Read-only v1 partition/feasibility preparation; never fit or score a model.

    Counts assume successful eligible historical fits. They are upper bounds,
    not execution outcomes. Refit intentionally unions training and validation;
    only the three initial training/validation/test sets must be disjoint.
    """
    import csv
    import hashlib
    import io
    from pathlib import Path
    from .config import load_track_b_specification, TRACK_B_SPECIFICATION_SHA256

    spec = load_track_b_specification()
    source = Path(csv_path).read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    if digest != spec['sources']['canonical_csv_sha256']:
        raise ValueError('Canonical source differs from frozen Track B v1; reassessment is required.')
    records = list(csv.DictReader(io.StringIO(source.decode('utf-8-sig'))))
    keys = [(r['icd10_block'], int(r['year']), int(r['month_number'])) for r in records]
    if len(set(keys)) != len(keys):
        raise ValueError('Duplicate canonical block/month.')

    def month_index(label):
        year, month = map(int, label.split('-'))
        return year * 12 + month - 1

    def month_label(index):
        year, month = divmod(index, 12)
        return f'{year:04}-{month + 1:02}'

    def phase(observed, start, end):
        calendar = set(range(month_index(start), month_index(end) + 1))
        available = calendar & observed.keys()
        return dict(start=start, end=end, elapsed_months=len(calendar),
                    observed_count=len(available),
                    observed_months=[month_label(t) for t in sorted(available)],
                    unknown_months=[month_label(t) for t in sorted(calendar - available)],
                    observed_zero_months=[month_label(t) for t in sorted(available) if observed[t] == 0])

    def feasibility(observed, period):
        available = {month_index(t) for t in period['observed_months']}
        rules = spec['residuals']
        lags = spec['features']['calendar_lags']
        origins = {t for t in available
                   if sum(u < t for u in available) >= rules['minimum_observed_months']
                   and t - min(available) >= rules['minimum_elapsed_calendar_months']
                   and t - 1 in available}
        usable = {t for t in origins if any(t - lag in origins for lag in lags)}
        pairs = [(t, t - spec['mase']['season_calendar_months']) for t in sorted(available)
                 if t - spec['mase']['season_calendar_months'] in available]
        scale = (sum(abs(observed[t] - observed[u]) for t, u in pairs) / len(pairs)
                 if pairs else None)
        reason = ('insufficient_pairs' if len(pairs) < spec['mase']['minimum_observed_pairs']
                  else 'nonfinite_scale' if not math.isfinite(scale)
                  else 'zero_scale' if scale <= 0 else None)
        return dict(eligible_error_target_months=[month_label(t) for t in sorted(origins)],
                    potential_usable_rows=len(usable),
                    usable_target_months=[month_label(t) for t in sorted(usable)],
                    lag_available_rows={str(lag): sum(t - lag in origins for t in usable) for lag in lags},
                    row_requirement_met=len(usable) >= spec['features']['minimum_usable_rows'],
                    mase_pair_count=len(pairs), mase_scale=scale if reason is None else None,
                    mase_undefined_reason=reason,
                    mase_pairs=[[month_label(t), month_label(u)] for t, u in pairs],
                    execution_status='NOT_RUN', counts_assume_successful_historical_fits=True)

    blocks = []
    for partition in spec['partitions']:
        code = partition['block']
        observed = {int(r['year']) * 12 + int(r['month_number']) - 1: float(r['consultation_count'])
                    for r in records if r['icd10_block'] == code
                    and r['observation_status'] in ('observed', 'observed_zero')}
        val, test = partition['validation_year'], partition['test_year']
        training = phase(observed, partition['training_start'], partition['training_end'])
        validation = phase(observed, f'{val}-01', f'{val}-12')
        testing = phase(observed, f'{test}-01', f'{test}-12')
        refit = phase(observed, partition['training_start'], f'{val}-12')
        sets = [set(p['observed_months']) for p in (training, validation, testing)]
        if any(sets[i] & sets[j] for i in range(3) for j in range(i + 1, 3)):
            raise ValueError('Track B initial partitions overlap.')
        if set(refit['observed_months']) != sets[0] | sets[1]:
            raise ValueError('Refit must contain only initial training plus validation.')
        if validation['observed_count'] != 12 or testing['observed_count'] != 12:
            raise ValueError('Track B requires twelve observed validation and test targets.')
        last_refit = month_index(refit['observed_months'][-1])
        last_observed = max(observed)
        future_start = month_index(spec['future']['target_start'])
        future_end = month_index(spec['future']['target_end'])
        full = phase(observed, partition['training_start'], month_label(last_observed))
        blocks.append(dict(block=code, initial_training=training, validation=validation,
            refit=refit, test=testing, full_history=full, test_scope=partition['test_scope'],
            test_reference_origin=f'{test - 1}-12-31',
            test_data_leads=[month_index(t) - last_refit for t in testing['observed_months']],
            test_bridge_months=month_index(testing['start']) - last_refit - 1,
            future_reference_origin=spec['future']['reference_origin'],
            future_target_months=[month_label(t) for t in range(future_start, future_end + 1)],
            last_observed_month=month_label(last_observed),
            future_bridge_months=future_start - last_observed - 1,
            future_data_leads=list(range(future_start - last_observed, future_end - last_observed + 1)),
            feasibility={name: feasibility(observed, part) for name, part in
                         [('initial_training', training), ('refit', refit), ('full_history', full)]},
            execution_inventory={field: None for field in spec['statuses']['inventory_fields']},
            execution_status='NOT_RUN'))
    return dict(protocol_id=spec['protocol_id'], specification_sha256=TRACK_B_SPECIFICATION_SHA256,
                dataset_sha256=digest, approval_status='not_assessed_by_preparation',
                models_fitted=0, models_scored=0, blocks=blocks)
