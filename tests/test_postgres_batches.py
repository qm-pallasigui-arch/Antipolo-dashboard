"""Opt-in queue acceptance against a disposable private PostgreSQL schema.

These contracts also run on SQLite so the test scenarios remain executable
without cloud credentials. PostgreSQL skips are not cloud acceptance evidence.
"""
import json
import os
import secrets
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from dashboard.monthly.store import Store
from dashboard.monthly.repositories.batch_repository import BatchRepository, BatchInterrupted
from dashboard.monthly.repositories.ranking_repository import RankingRepository
from dashboard.monthly.forecast import ForecastService
from dashboard.monthly.forecasting.hybrid import HybridModel
from tests import test_monthly_system as acceptance
from tests import test_forecast_batches as contracts
from tests.test_hybrid_forecast import workflow


@pytest.fixture(params=['sqlite', 'postgres'])
def store(request, tmp_path, monkeypatch):
    if request.param == 'sqlite':
        yield Store(tmp_path / 'acceptance.sqlite3', is_prototype=True)
        return
    url = os.environ.get('TEST_SUPABASE_DATABASE_URL')
    if not url:
        pytest.skip('Dedicated PostgreSQL test connection not configured')
    import psycopg
    from psycopg import sql
    schema = 'antipolo_test_' + secrets.token_hex(8)
    monkeypatch.setenv('MONTHLY_DATABASE_SCHEMA', schema)
    try:
        yield Store(tmp_path / 'cloud-test', database_url=url, is_prototype=True)
    finally:
        assert schema.startswith('antipolo_test_') and len(schema) == 30
        with psycopg.connect(url, sslmode='require', connect_timeout=15) as db:
            db.execute(sql.SQL('DROP SCHEMA IF EXISTS {} CASCADE').format(sql.Identifier(schema)))


@pytest.fixture
def users(store):
    return acceptance.users.__wrapped__(store)


@pytest.mark.parametrize('contract', [
    contracts.test_two_supervisors_take_queue_only_once,
    contracts.test_expired_worker_is_recovered_and_cannot_save_late_results,
    contracts.test_cancel_preserves_completed_values_and_blocks_ranking,
    contracts.test_completed_ranking_cannot_be_cancelled,
])
def test_queue_contracts(store, users, contract):
    contract(store, users)


def test_reopened_store_retains_queue_and_attempt_history(store, users):
    dataset = acceptance.activate(store, users[0])
    first = ForecastService(store).submit(users[0])
    BatchRepository(store).cancel(users[0], first['id'])
    second = ForecastService(store).submit(users[0])
    reopened = Store(store.path, database_url=store.database_url, is_prototype=True)
    repo = BatchRepository(reopened)
    assert repo.take_next()['id'] == second['id']
    assert repo.take_next() is None
    repo.stopped(second, 'interrupted', 'Synthetic restart acceptance')
    reopened_again = Store(store.path, database_url=store.database_url, is_prototype=True)
    history = BatchRepository(reopened_again).history(dataset['dataset_signature'])
    assert [(b['id'], b['status']) for b in history] == [(second['id'], 'interrupted'), (first['id'], 'cancelled')]


def test_cancellation_races_atomic_ranking_publication(store, users):
    acceptance.activate(store, users[0])
    service = ForecastService(store, HybridModel(workflow))
    # Obtain a valid result payload, then race publication for the next batch.
    result = service.run_all(users[0])
    batch = service.submit(users[0])
    repo = BatchRepository(store)
    repo.take_next()
    gate = threading.Barrier(2)

    def cancel():
        gate.wait(timeout=10)
        try:
            repo.cancel(users[0], batch['id'])
            return 'cancelled'
        except ValueError:
            return 'already_finished'

    def publish():
        gate.wait(timeout=10)
        try:
            RankingRepository(store).save(dict(result, ranking_run_id=secrets.token_hex(16),
                forecast_run_group_id=batch['id']), batch=batch, finish_batch=True)
            return 'published'
        except BatchInterrupted:
            return 'fenced'

    with ThreadPoolExecutor(max_workers=2) as pool:
        cancellation = pool.submit(cancel)
        publication = pool.submit(publish)
        outcomes = (cancellation.result(timeout=30), publication.result(timeout=30))
    assert outcomes in [('cancelled', 'fenced'), ('already_finished', 'published')]
    current = repo.get(batch['id'])
    with store.connect() as db:
        rows = db.execute('SELECT payload FROM rankings').fetchall()
    published = any(json.loads(r[0])['forecast_run_group_id'] == batch['id'] for r in rows)
    assert published == (outcomes[1] == 'published')
    assert (current['status'] in ('completed', 'partial')) == published
