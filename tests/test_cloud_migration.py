"""Migration snapshots preserve local data; PostgreSQL import is opt-in."""
import json
import os
import secrets
import sqlite3

import pytest

from dashboard.monthly.forecast import ForecastService
from dashboard.monthly.forecasting.hybrid import HybridModel
from dashboard.monthly.repositories.batch_repository import BatchRepository
from dashboard.monthly.security import create_user
from dashboard.monthly.store import Store
from tests import test_monthly_system as acceptance
from tests.test_hybrid_forecast import workflow
from tools.migrate_to_supabase import apply_snapshot, inventory, read_snapshot, snapshot


@pytest.fixture
def source(tmp_path):
    store = Store(tmp_path / 'source.sqlite3', is_prototype=True)
    admin, viewer = acceptance.users.__wrapped__(store)
    acceptance.activate(store, admin)
    ForecastService(store, HybridModel(workflow)).run_all(admin)
    return store, admin, viewer


def test_snapshot_preserves_every_table_and_original_source(source, tmp_path):
    store, _, _ = source
    before = inventory(read_snapshot(store.path))
    backup = tmp_path / 'backup.sqlite3'
    assert snapshot(store.path, backup) == before
    assert inventory(read_snapshot(store.path)) == before
    assert before['users']['rows'] == 2
    assert before['forecast_values']['rows'] == 24
    with sqlite3.connect(backup) as db:
        assert db.execute('SELECT raw FROM datasets').fetchone()[0]
        payload = json.loads(db.execute('SELECT payload FROM datasets').fetchone()[0])
        counts = [row['consultation_count'] for row in payload['observations']]
        assert None in counts and 0 in counts
    with pytest.raises(FileExistsError):
        snapshot(store.path, backup)


def test_migration_rejects_active_jobs(source, tmp_path):
    store, admin, _ = source
    batch = ForecastService(store).submit(admin)
    with pytest.raises(ValueError, match='Resolve queued'):
        snapshot(store.path, tmp_path / 'queued-backup.sqlite3')
    assert BatchRepository(store).get(batch['id'])['status'] == 'queued'


def test_unknown_tables_are_not_silently_omitted(source, tmp_path):
    store, _, _ = source
    with store.connect() as db:
        db.execute('CREATE TABLE unexpected_provenance (value TEXT)')
    with pytest.raises(ValueError, match='silently omitted'):
        snapshot(store.path, tmp_path / 'unknown-backup.sqlite3')


def test_legacy_fourteen_table_snapshot_upgrades_without_changing_existing_content(source, tmp_path):
    store, _, _ = source
    backup = tmp_path / 'legacy.sqlite3'
    snapshot(store.path, backup)
    with sqlite3.connect(backup) as db:
        for table in ('mfa_credentials', 'mfa_challenges', 'mfa_recovery_codes', 'mfa_failures'):
            db.execute(f'DROP TABLE {table}')
    before = inventory(read_snapshot(backup))
    assert len(before) == 14
    Store(backup, is_prototype=True)
    after = inventory(read_snapshot(backup))
    assert len(after) == 18
    assert all(after[table] == value for table, value in before.items())
    assert all(after[table]['rows'] == 0 for table in set(after) - set(before))


@pytest.mark.skipif(not os.environ.get('TEST_SUPABASE_DATABASE_URL'), reason='Dedicated PostgreSQL migration test connection not configured')
def test_real_postgres_import_preserves_data_and_identity_sequences(source, tmp_path, monkeypatch):
    import psycopg
    from psycopg import sql
    store, admin, _ = source
    # Exercise digits that PostgreSQL's legacy float output setting truncates.
    with store.connect() as db:
        db.execute('UPDATE forecast_batches SET heartbeat=?', (1796130002.7132244,))
        db.execute('UPDATE forecast_values SET forecast_value=?', (1.2345678901234567,))
    backup = tmp_path / 'backup.sqlite3'
    expected = snapshot(store.path, backup)
    schema = 'antipolo_test_' + secrets.token_hex(8)
    url = os.environ['TEST_SUPABASE_DATABASE_URL']
    env = dict(MONTHLY_DATABASE_URL=url, MONTHLY_DATABASE_SCHEMA=schema,
               MONTHLY_SECRET_KEY='test-only-' + secrets.token_hex(32), MONTHLY_COOKIE_SECURE='1')
    try:
        assert apply_snapshot(backup, env) == expected
        with pytest.raises(ValueError, match='already exists'):
            apply_snapshot(backup, env)
        monkeypatch.setenv('MONTHLY_DATABASE_SCHEMA', schema)
        migrated = Store(tmp_path / 'target', database_url=url, is_prototype=True)
        with migrated.connect() as db:
            largest = db.execute('SELECT MAX(id) FROM users').fetchone()[0]
        new_id = create_user(migrated, 'after-migration', 'a-long-new-password', actor=admin)
        assert new_id > largest
        assert inventory(read_snapshot(store.path)) == expected
    finally:
        assert schema.startswith('antipolo_test_') and len(schema) == 30
        with psycopg.connect(url, sslmode='require', connect_timeout=15) as db:
            db.execute(sql.SQL('DROP SCHEMA IF EXISTS {} CASCADE').format(sql.Identifier(schema)))
