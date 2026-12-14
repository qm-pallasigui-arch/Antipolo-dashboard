"""Synthetic software contracts; these tests do not approve thesis methodology."""
import ast
import copy
import json
from pathlib import Path

import pytest

from tests.test_monthly_system import activate
from tests import test_monthly_system as acceptance
from dashboard.monthly.forecast import ForecastService, ModelFailure
from dashboard.monthly.forecasting.config import CANDIDATE_BLOCKS
from dashboard.monthly.forecasting.features import validate_error_rows
from dashboard.monthly.forecasting.hybrid import HybridModel
from dashboard.monthly.forecasting.errors import ForecastComponentError
from dashboard.monthly.repositories.forecast_repository import ForecastRepository
from dashboard.monthly.repositories.ranking_repository import RankingRepository
from dashboard.monthly.services.ranking_service import rank_forecasts
from dashboard.monthly.reports import build_report, export_csv, export_html
from dashboard.monthly.store import Store


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / 'hybrid.sqlite3')


@pytest.fixture
def users(store):
    return acceptance.users.__wrapped__(store)


def workflow(rows, dates):
    if not rows:
        raise ForecastComponentError('xgboost_insufficient_history', 'No observations in synthetic workflow.')
    assert dates == [f'2026-{m:02}-01' for m in range(1, 13)]
    assert any(r['year'] == 2020 and r['consultation_count'] is None for r in rows)
    return dict(base_model='Prophet', residual_model='XGBoost', correction_status='completed',
                base_forecast=[2.0] * 12, correction=[-3.0] + [1.0] * 11,
                evaluation={'status': 'synthetic test only'})


def configured(store):
    return ForecastService(store, HybridModel(workflow))


def test_hybrid_chronology_persistence_failure_and_activation(store, users):
    admin, viewer = users
    dataset = activate(store, admin)
    service = configured(store)
    with pytest.raises(PermissionError):
        service.run_all(viewer)
    with pytest.raises(ModelFailure):
        service.run(admin, 'B90-B94')
    for horizon in (0, 3, 13, True, 12.0):
        with pytest.raises(ValueError):
            service.run(admin, 'A00-A09', horizon)
    result = service.run(admin, 'A00-A09')
    assert result['forecast_values'][0]['month'] == '2026-01'
    assert result['forecast_values'][-1]['month'] == '2026-12'
    assert result['forecast_values'][0]['consultation_count'] == 0
    assert result['forecast_values'][1]['consultation_count'] == 3
    assert result['model_name'] == 'Prophet + XGBoost'
    assert Store(store.path).latest_forecast(dataset['dataset_signature'], 'A00-A09') == result
    assert ',forecast' in export_csv(build_report(store, viewer, 'A00-A09'))

    def failed(rows, dates):
        raw = workflow(rows, dates)
        raw['correction_status'] = 'failed'
        return raw
    with pytest.raises(ModelFailure, match='No substitute'):
        ForecastService(store, HybridModel(failed)).run(admin, 'A00-A09')
    assert store.latest_forecast(dataset['dataset_signature'], 'A00-A09') == result
    with store.connect() as db:
        failed_result = json.loads(db.execute("SELECT payload FROM forecasts WHERE status='xgboost_failed'").fetchone()[0])
    assert 'forecast_values' not in failed_result
    second = activate(store, admin, 22)
    assert store.latest_forecast(second['dataset_signature'], 'A00-A09') is None


def test_batch_ranking_and_report(store, users):
    admin, viewer = users
    dataset = activate(store, admin)
    ranking = configured(store).run_all(admin)
    assert len(ranking['rankings']) == 2
    assert ranking['top_five'] == [] and ranking['top_five_status'] == 'unavailable'
    assert ranking['rankings'][0]['projected_total'] == 33
    assert ranking['warnings'] and len(ranking['failed_blocks']) == 5
    assert RankingRepository(Store(store.path)).latest(dataset['dataset_signature']) == ranking
    report = build_report(store, viewer, 'A00-A09')
    assert report['projected_ranking'] == ranking
    assert 'Projected Top Five' in export_html(report)
    second = activate(store, admin, 8)
    assert RankingRepository(store).latest(second['dataset_signature']) is None


def test_rank_all_seven_and_reject_incomparable_results(store, users):
    admin, _ = users
    dataset = activate(store, admin)
    template = configured(store).run(admin, 'A00-A09', group_id='group')
    results = []
    for i, code in enumerate(CANDIDATE_BLOCKS):
        result = copy.deepcopy(template)
        result.update(icd10_block=code, forecast_run_id=code)
        for value in result['forecast_values']:
            value['consultation_count'] = i
        results.append(result)
    ranking = rank_forecasts(results, dataset['dataset_signature'], 'group')
    assert len(ranking['rankings']) == 7 and len(ranking['top_five']) == 5
    assert ranking['rankings'][0]['icd10_block'] == 'B90-B94'
    assert ranking['rankings'][0]['projected_total'] == 72
    for field, value in [('dataset_signature', 'stale'), ('forecast_run_group_id', 'other'), ('model_name', 'Legacy'), ('forecast_status', 'failed')]:
        altered = copy.deepcopy(results)
        altered[0][field] = value
        with pytest.raises(ValueError):
            rank_forecasts(altered, dataset['dataset_signature'], 'group')
    altered = copy.deepcopy(results)
    altered[0]['forecast_values'][0]['month'] = '2025-01'
    with pytest.raises(ValueError):
        rank_forecasts(altered, dataset['dataset_signature'], 'group')
    assert rank_forecasts([], dataset['dataset_signature'], 'empty')['top_five'] == []


def test_legacy_records_never_become_live(store, users):
    admin, _ = users
    dataset = activate(store, admin)
    with store.connect() as db:
        db.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,?)', ('legacy', dataset['dataset_signature'], 'A00-A09', 'completed', json.dumps({'prototype': True}), '2099'))
    assert ForecastRepository(store).completed(dataset['dataset_signature']) == []


def test_error_training_rejects_in_sample_targets():
    with pytest.raises(ValueError, match='after'):
        validate_error_rows([{'training_cutoff': '2025-12-01', 'target_month': '2025-12-01'}])
    assert validate_error_rows([{'training_cutoff': '2024-12-01', 'target_month': '2025-01-01'}])


def test_no_legacy_production_imports():
    forbidden = ('archive', 'icd_forecast', 'icd_inference', 'prototype_adapter')
    for path in Path('dashboard').rglob('*.py'):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [n.name for n in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or '']
            else:
                continue
            assert not any(part in name.split('.') for name in names for part in forbidden), path


def test_track_b_frozen_search_and_prototype_remain_separate():
    from dashboard.monthly.forecasting.config import (
        PrototypeModelConfig, load_track_b_specification, track_b_candidate_manifest)

    spec = load_track_b_specification()
    spec['features']['minimum_usable_rows'] = 1
    assert load_track_b_specification()['features']['minimum_usable_rows'] == 12
    assert PrototypeModelConfig().residual_method == 'in_sample'
    assert PrototypeModelConfig().min_residual_rows == 5
    manifest = track_b_candidate_manifest()
    ledger = manifest['ledger']
    assert len(ledger) == 714
    assert len({(r['block'], r['model'], r['prophet_id'], r['xgboost_id'], r['alpha'])
                for r in ledger}) == 714
    assert all(r['execution_status'] == 'NOT_RUN' and r['selected'] is None
               and all(r[m] is None for m in ('mae', 'rmse', 'mase')) for r in ledger)
    assert manifest['prophet_candidates'][2]['candidate_id'] == 'P03'
    assert manifest['prophet_candidates'][2]['parameters']['changepoint_prior_scale'] == .05
    assert manifest['prophet_candidates'][2]['parameters']['seasonality_prior_scale'] == 1
    assert manifest['xgboost_candidates'][0]['parameters']['n_estimators'] == 100


def test_track_b_rejects_changed_specification(monkeypatch):
    from dashboard.monthly.forecasting.config import load_track_b_specification

    original = Path.read_text

    def changed(path, *args, **kwargs):
        text = original(path, *args, **kwargs)
        if path.name == 'track_b_v1.json':
            return text.replace('"minimum_usable_rows": 12', '"minimum_usable_rows": 11')
        return text

    monkeypatch.setattr(Path, 'read_text', changed)
    with pytest.raises(ValueError, match='versioned amendment'):
        load_track_b_specification()


def _synthetic_track_b_approval():
    """TEST FIXTURE ONLY. Not a real approval or a saved approval record."""
    from dashboard.monthly.forecasting.config import (
        TRACK_B_PROTOCOL_ID, TRACK_B_SPECIFICATION_SHA256, load_track_b_specification)

    return dict(status='approved', protocol_id=TRACK_B_PROTOCOL_ID,
        specification_sha256=TRACK_B_SPECIFICATION_SHA256,
        dataset_sha256=load_track_b_specification()['sources']['canonical_csv_sha256'],
        approved_groups=[f'B{i:02}' for i in range(1, 9)], approved_exceptions=[],
        reviewers=[dict(name='Synthetic test researcher', role='researcher', approved_on='2020-01-01'),
                   dict(name='Synthetic test adviser', role='adviser', approved_on='2020-01-01')])


@pytest.mark.parametrize('change', [
    {'status': 'intention_to_proceed'}, {'dataset_sha256': 'wrong'},
    {'specification_sha256': 'wrong'}, {'protocol_id': 'TRACK-B-other'},
    {'approved_groups': ['B01']}, {'approved_groups': [1, None]},
    {'approved_exceptions': ['Use eleven residual rows']},
    {'reviewers': []}, {'reviewers': [{'name': 'Synthetic', 'role': 'researcher',
                                    'approved_on': '2020-01-01'}]},
    {'reviewers': [{'name': 'Synthetic', 'role': 'adviser', 'approved_on': '2999-01-01'}]},
])
def test_track_b_incomplete_approval_fails_closed(change):
    from dashboard.monthly.forecasting.config import MethodologyPending, require_track_b_approval

    with pytest.raises(MethodologyPending):
        require_track_b_approval({**_synthetic_track_b_approval(), **change})


def test_track_b_approval_contract_requires_record():
    from dashboard.monthly.forecasting.config import MethodologyPending, require_track_b_approval

    with pytest.raises(MethodologyPending):
        require_track_b_approval(None)
    # Verifies metadata shape only; this is not evidence of academic approval.
    assert require_track_b_approval(_synthetic_track_b_approval()) is None


def test_track_b_canonical_partitions_and_sparse_block_boundaries():
    from dashboard.monthly.forecasting.evaluation import prepare_track_b_manifest

    source = Path(__file__).resolve().parents[1] / 'Antipolo_ICD10_Canonical_Monthly_2016_2025.csv'
    before = source.read_bytes()
    manifest = prepare_track_b_manifest(source)
    assert source.read_bytes() == before
    assert manifest['models_fitted'] == manifest['models_scored'] == 0
    blocks = {row['block']: row for row in manifest['blocks']}
    assert set(blocks) == set(CANDIDATE_BLOCKS)
    for block in blocks.values():
        training, validation, testing = [set(block[k]['observed_months'])
                                       for k in ('initial_training', 'validation', 'test')]
        assert not training & validation and not training & testing and not validation & testing
        assert set(block['refit']['observed_months']) == training | validation
        assert len(validation) == len(testing) == 12
        assert block['execution_status'] == 'NOT_RUN'
        assert all(v is None for v in block['execution_inventory'].values())
    a80 = blocks['A80-A89']
    assert a80['initial_training']['observed_months'] == [f'2023-{m:02}' for m in range(1, 13)]
    assert [a80['feasibility'][p]['potential_usable_rows'] for p in
            ('initial_training', 'refit', 'full_history')] == [0, 0, 11]
    assert not a80['feasibility']['full_history']['row_requirement_met']
    b85, b90 = blocks['B85-B89'], blocks['B90-B94']
    assert b85['test_data_leads'] == list(range(25, 37))
    assert b85['test_bridge_months'] == 24 and b85['test_scope'] == 'long_gap'
    assert b85['future_bridge_months'] == 48 and b85['future_data_leads'] == list(range(49, 61))
    assert b90['future_bridge_months'] == 72 and b90['future_data_leads'] == list(range(73, 85))
    assert b85['feasibility']['refit']['potential_usable_rows'] == 11
    assert b90['feasibility']['refit']['potential_usable_rows'] == 11
    assert '2021-01' not in b85['feasibility']['full_history']['eligible_error_target_months']
    assert '2021-02' in b85['feasibility']['full_history']['eligible_error_target_months']
    assert blocks['A15-A19']['feasibility']['initial_training']['mase_pair_count'] == 0
    assert blocks['A15-A19']['feasibility']['initial_training']['mase_scale'] is None
    assert blocks['A15-A19']['feasibility']['refit']['mase_scale'] == 6
    for code in ('B25-B34', 'A15-A19'):
        assert blocks[code]['feasibility']['initial_training']['lag_available_rows']['12'] == 0
    assert '2016-01' in blocks['A15-A19']['initial_training']['observed_zero_months']
    assert '2020-01' in blocks['A00-A09']['initial_training']['unknown_months']


def test_track_b_changed_source_is_not_silently_accepted(tmp_path):
    from dashboard.monthly.forecasting.evaluation import prepare_track_b_manifest

    altered = tmp_path / 'different.csv'
    altered.write_text('year,month_number,icd10_block,consultation_count\n2025,1,A80-A89,1\n')
    with pytest.raises(ValueError, match='Canonical source differs'):
        prepare_track_b_manifest(altered)
