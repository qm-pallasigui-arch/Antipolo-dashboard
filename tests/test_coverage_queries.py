"""Coverage summaries retain latest-attempt semantics with one history query."""
from contextlib import contextmanager
import json

import pytest

from dashboard.monthly.forecasting.config import CANDIDATE_BLOCKS, MODEL_NAME, MODEL_VERSION
from dashboard.monthly.store import Store
from dashboard.monthly.views import grouped_failures


def save_attempt(store, identity, block, date, **changes):
    result = dict(model_name=MODEL_NAME, model_version=MODEL_VERSION,
                  is_prototype=store.is_prototype,
                  methodology_status='provisional' if store.is_prototype else 'approved',
                  configuration_signature=store.model_config.signature,
                  forecast_status='prophet_failed', forecast_run_group_id='batch',
                  forecast_run_id=identity, icd10_block=block, failure_reason='Synthetic failure')
    result.update(changes)
    with store.connect() as db:
        db.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,?)',
                   (identity, 'synthetic', block, result['forecast_status'], json.dumps(result), date))
    return result


@pytest.mark.parametrize('mode', [True, False])
def test_batched_attempts_preserve_compatibility_latest_failure_and_running(tmp_path, mode):
    store = Store(tmp_path / 'state.sqlite3', is_prototype=mode)
    expected = {}
    for i, block in enumerate(CANDIDATE_BLOCKS):
        save_attempt(store, f'old-{i}', block, '2026-01-01', forecast_status='hybrid_completed')
        status = ('prophet_failed', 'running', 'hybrid_completed')[i % 3]
        expected[block] = save_attempt(store, f'current-{i}', block, '2026-02-01', forecast_status=status)
        save_attempt(store, f'wrong-model-{i}', block, '2026-03-01', model_version='incompatible')
        save_attempt(store, f'wrong-mode-{i}', block, '2026-04-01', is_prototype=not mode)
        save_attempt(store, f'wrong-method-{i}', block, '2026-05-01', methodology_status='unknown')
        if mode:
            save_attempt(store, f'wrong-config-{i}', block, '2026-06-01', configuration_signature='other')
    with store.connect() as db:
        db.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,?)',
                   ('unrelated', 'other-dataset', CANDIDATE_BLOCKS[0], 'failed', 'invalid-json', '2026-12-01'))
    assert store.latest_model_runs('synthetic', CANDIDATE_BLOCKS) == expected
    assert expected == {block: store.latest_model_run('synthetic', block) for block in CANDIDATE_BLOCKS}
    assert store.latest_model_runs('synthetic', [CANDIDATE_BLOCKS[0], 'missing']) == {CANDIDATE_BLOCKS[0]: expected[CANDIDATE_BLOCKS[0]]}
    assert store.latest_model_runs('missing', CANDIDATE_BLOCKS) == {}


def test_grouping_queries_once_preserves_order_batch_filter_and_freshness(tmp_path, monkeypatch):
    store = Store(tmp_path / 'state.sqlite3')
    codes = list(CANDIDATE_BLOCKS)
    dataset = {'dataset_signature': 'synthetic', 'blocks': [{'icd10_block': c} for c in codes]}
    for i, code in enumerate(codes):
        save_attempt(store, f'run-{i}', code, '2026-01-01',
                     forecast_status='running' if i == 2 else 'hybrid_completed' if i == 3 else 'prophet_failed',
                     forecast_run_group_id='other' if i == 1 else 'batch')
    original = store.connect
    queries = []

    @contextmanager
    def connect():
        with original() as db:
            db.set_trace_callback(lambda sql: queries.append(sql) if sql.startswith('SELECT') else None)
            yield db
    monkeypatch.setattr(store, 'connect', connect)
    messages = grouped_failures(store, dataset)
    assert len(queries) == 1
    assert len(messages) == 1 and messages[0].startswith(', '.join(codes[:2] + codes[4:]) + ': ')
    queries.clear()
    messages = grouped_failures(store, dataset, {'id': 'batch'})
    assert len(queries) == 1
    assert messages[0].startswith(', '.join([codes[0]] + codes[4:]) + ': ')
    save_attempt(store, 'new-success', codes[0], '2026-02-01', forecast_status='hybrid_completed')
    assert codes[0] not in grouped_failures(store, dataset, {'id': 'batch'})[0]


def test_empty_block_list_does_not_connect(tmp_path, monkeypatch):
    store = Store(tmp_path / 'state.sqlite3')
    def unexpected():
        raise AssertionError('Empty block list opened a connection')
    monkeypatch.setattr(store, 'connect', unexpected)
    assert store.latest_model_runs('synthetic', []) == {}
