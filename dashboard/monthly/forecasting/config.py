"""Central provisional settings. These are not approved Chapter 3 parameters."""
from dataclasses import asdict, dataclass, field
import hashlib
import json
import os
from pathlib import Path

MODEL_NAME = 'Prophet + XGBoost'
MODEL_VERSION = '3'
FORECAST_HORIZON_MONTHS = 12
CANDIDATE_BLOCKS = ('A00-A09', 'A15-A19', 'A80-A89', 'B00-B09', 'B25-B34', 'B85-B89', 'B90-B94')
METHOD_PENDING = ('Final thesis results require approved Chapter 3 methodology. '
                  'Provisional prototype forecasting is available when PROTOTYPE_MODE=true.')
PROTOTYPE_NOTICE = 'PROTOTYPE — provisional settings; not final thesis analytical results.'
RANKING_SCOPE = 'The Projected Top Five is limited to forecastable ICD-10 blocks represented in the supplied 2016–2025 DOH Top-Five dataset.'
FORECAST_STATUSES = ('running', 'hybrid_completed', 'prophet_only_fallback',
                    'xgboost_insufficient_history', 'xgboost_failed', 'prophet_failed', 'forecast_failed')


class MethodologyPending(ValueError):
    pass


@dataclass(frozen=True)
class PrototypeModelConfig:
    configuration_name: str = 'PROVISIONAL_MODEL_CONFIG'
    seed: int = 12345
    threads: int = 1
    lags: int = 12
    min_evaluation_observations: int = 17
    min_residual_rows: int = 5
    residual_method: str = 'in_sample'
    evaluation_split: str = 'last_reported_year'
    mase_season_months: int = 12
    gap_handling: str = 'actual_dates_native_missing_lags'
    correction_clip: float = 1.0
    correction_weight: float = 0.1
    prophet: dict = field(default_factory=lambda: dict(yearly_seasonality=True,
        weekly_seasonality=False, daily_seasonality=False, seasonality_mode='additive', uncertainty_samples=0))
    xgboost: dict = field(default_factory=lambda: dict(max_depth=6, learning_rate=0.3,
        n_estimators=1000, subsample=0.9, colsample_bytree=0.9, reg_alpha=1.0, reg_lambda=1.0))

    def __post_init__(self):
        import math
        for name in ('seed', 'threads', 'lags', 'min_evaluation_observations', 'min_residual_rows', 'mase_season_months'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < (0 if name == 'seed' else 1):
                raise ValueError(f'Invalid prototype setting: {name}')
        for name in ('correction_clip', 'correction_weight'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f'Invalid prototype setting: {name}')
        if self.residual_method != 'in_sample' or self.evaluation_split != 'last_reported_year':
            raise ValueError('This prototype implements in-sample residuals and a generic last-reported-year split only.')
        if self.gap_handling != 'actual_dates_native_missing_lags':
            raise ValueError('Unsupported gap handling setting.')
        if self.prophet.get('uncertainty_samples') != 0:
            raise ValueError('Uncertainty intervals are not implemented in this prototype.')
        if 'n_jobs' in self.xgboost or 'random_state' in self.xgboost:
            raise ValueError('Configure CPU threads and seed through the dedicated settings.')

    def snapshot(self):
        return asdict(self)

    @property
    def signature(self):
        return hashlib.sha256(json.dumps(self.snapshot(), sort_keys=True, allow_nan=False).encode()).hexdigest()


def prototype_mode():
    value = os.environ.get('PROTOTYPE_MODE', 'true').lower()
    if value not in ('true', 'false'):
        raise ValueError('PROTOTYPE_MODE must be true or false.')
    return value == 'true'


def load_prototype_config():
    path = os.environ.get('PROTOTYPE_CONFIG_PATH')
    return PrototypeModelConfig(**json.loads(Path(path).read_text(encoding='utf-8'))) if path else PrototypeModelConfig()


# Preparation-only specification. The operational prototype never loads this file.
TRACK_B_PROTOCOL_ID = 'TRACK-B-20261214-v1'
TRACK_B_SPECIFICATION_SHA256 = '2043cdbabbea202efcf08eadfc676e1a275acb5b7be4bb7bebea12a15f919ac7'


def load_track_b_specification():
    """Return a fresh, integrity-checked snapshot; this is not academic approval."""
    snapshot = json.loads(Path(__file__).with_name('track_b_v1.json').read_text(encoding='utf-8'))
    encoded = json.dumps(snapshot, sort_keys=True, separators=(',', ':'),
                         ensure_ascii=True, allow_nan=False).encode('utf-8')
    if hashlib.sha256(encoded).hexdigest() != TRACK_B_SPECIFICATION_SHA256:
        raise ValueError('Track B v1 specification changed; a versioned amendment is required.')
    return snapshot


def track_b_candidate_manifest():
    """Enumerate the unexecuted search; no models, stores or files are opened."""
    from itertools import product

    spec = load_track_b_specification()
    p_grid = spec['prophet']['grid']
    x_grid = spec['xgboost']['grid']
    prophets = [dict(candidate_id=f'P{i:02}', parameters={**spec['prophet']['fixed'],
                    'changepoint_prior_scale': cp, 'seasonality_prior_scale': sp})
                for i, (cp, sp) in enumerate(product(p_grid['changepoint_prior_scale'],
                                                    p_grid['seasonality_prior_scale']), 1)]
    residuals = [dict(candidate_id=f'X{i:02}', parameters={**spec['xgboost']['fixed'],
                     'max_depth': depth, 'learning_rate': rate, 'n_estimators': trees})
                 for i, (depth, rate, trees) in enumerate(product(x_grid['max_depth'],
                    x_grid['learning_rate'], x_grid['n_estimators']), 1)]
    ledger = []
    for partition in spec['partitions']:
        for prophet in prophets:
            ledger.append(dict(block=partition['block'], model='Prophet',
                prophet_id=prophet['candidate_id'], xgboost_id=None, alpha=None,
                execution_status='NOT_RUN', mae=None, rmse=None, mase=None, selected=None))
            for residual in residuals:
                for alpha in spec['combination']['alphas']:
                    ledger.append(dict(block=partition['block'], model='Prophet + XGBoost',
                        prophet_id=prophet['candidate_id'], xgboost_id=residual['candidate_id'],
                        alpha=alpha, execution_status='NOT_RUN', mae=None, rmse=None,
                        mase=None, selected=None))
    return dict(protocol_id=TRACK_B_PROTOCOL_ID, specification_sha256=TRACK_B_SPECIFICATION_SHA256,
                prophet_candidates=prophets, xgboost_candidates=residuals, ledger=ledger)


def require_track_b_approval(record):
    """Check approval metadata, not reviewer identity/authenticity. Never invent approval.

    This preparation contract is not yet connected to a model executor. The future
    executor must call it before fitting and retain the supplied approval evidence.
    """
    from datetime import date

    spec = load_track_b_specification()
    if not isinstance(record, dict):
        raise MethodologyPending('Track B requires a recorded researcher/adviser approval.')
    if (record.get('status') != 'approved' or
            record.get('protocol_id') != TRACK_B_PROTOCOL_ID or
            record.get('specification_sha256') != TRACK_B_SPECIFICATION_SHA256 or
            record.get('dataset_sha256') != spec['sources']['canonical_csv_sha256']):
        raise MethodologyPending('Track B approval must match the frozen protocol and dataset.')
    groups = record.get('approved_groups')
    if (not isinstance(groups, list) or not all(isinstance(group, str) for group in groups)
            or sorted(groups) != spec['approval']['required_groups']):
        raise MethodologyPending('Explicit approval of all B01-B08 groups is required.')
    if record.get('approved_exceptions') != []:
        raise MethodologyPending('Exceptions require an explicit versioned amendment; v1 cannot apply them.')
    reviewers = record.get('reviewers')
    if not isinstance(reviewers, list):
        raise MethodologyPending('Researcher and adviser reviewer records are required.')
    roles = set()
    for reviewer in reviewers:
        if not isinstance(reviewer, dict):
            raise MethodologyPending('Invalid reviewer record.')
        if not isinstance(reviewer.get('name'), str) or not reviewer['name'].strip():
            raise MethodologyPending('Each approval requires a reviewer name.')
        try:
            approved_on = date.fromisoformat(reviewer['approved_on'])
        except (KeyError, TypeError, ValueError) as exc:
            raise MethodologyPending('Each approval requires an ISO approval date.') from exc
        if approved_on > date.today():
            raise MethodologyPending('Approval cannot be future-dated.')
        role = reviewer.get('role')
        if role not in spec['approval']['required_roles']:
            raise MethodologyPending('Reviewer role must be researcher or adviser.')
        roles.add(role)
    if roles != set(spec['approval']['required_roles']):
        raise MethodologyPending('Both researcher and adviser approval must be recorded.')
