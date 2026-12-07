"""Real transaction and request isolation on a disposable PostgreSQL target."""
import os
import secrets

import pytest
from flask import Flask

from dashboard.monthly.repositories.database import RequestConnections
from dashboard.monthly.security import install_security
from dashboard.monthly.store import Store
from tests import test_monthly_system as acceptance

pytestmark = pytest.mark.skipif(not os.environ.get('TEST_SUPABASE_DATABASE_URL'),
                               reason='Dedicated PostgreSQL test connection not configured')


@pytest.fixture
def cloud_store(tmp_path, monkeypatch):
    import psycopg
    from psycopg import sql
    url = os.environ['TEST_SUPABASE_DATABASE_URL']
    schema = 'antipolo_request_test_' + secrets.token_hex(8)
    monkeypatch.setenv('MONTHLY_DATABASE_SCHEMA', schema)
    try:
        yield Store(tmp_path / 'isolated', database_url=url)
    finally:
        with psycopg.connect(url, sslmode='require') as db:
            db.execute(sql.SQL('DROP SCHEMA IF EXISTS {} CASCADE').format(sql.Identifier(schema)))


def test_reuse_preserves_commit_rollback_and_nested_independence(cloud_store):
    with cloud_store.connect() as db:
        db.execute('CREATE TABLE request_probe (id INTEGER PRIMARY KEY)')
    connections = RequestConnections(cloud_store.database_url, cloud_store.schema)
    try:
        with connections.connect() as db:
            first = db.connection
            db.execute('INSERT INTO request_probe VALUES (1)')
        with connections.connect() as db:
            assert db.connection is first
            assert db.execute('SELECT COUNT(*) FROM request_probe').fetchone()[0] == 1
        with pytest.raises(ValueError):
            with connections.connect() as outer:
                outer.execute('INSERT INTO request_probe VALUES (2)')
                with connections.connect() as inner:
                    assert inner.connection is not outer.connection
                    inner.execute('INSERT INTO request_probe VALUES (3)')
                raise ValueError('Roll back only the outer transaction')
        with connections.connect() as db:
            assert [r[0] for r in db.execute('SELECT id FROM request_probe ORDER BY id')] == [1, 3]
        import sqlite3
        with pytest.raises(sqlite3.IntegrityError):
            with connections.connect() as db:
                db.execute('INSERT INTO request_probe VALUES (1)')
        with connections.connect() as db:
            assert db.execute('SELECT COUNT(*) FROM request_probe').fetchone()[0] == 2
            precise = 1.2345678901234567
            assert db.execute('SELECT CAST(? AS DOUBLE PRECISION)', (precise,)).fetchone()[0] == precise
        opened = list(connections.connections)
    finally:
        connections.close()
    assert opened and all(c.closed for c in opened)


def test_http_cleanup_and_fresh_authorization(cloud_store, monkeypatch):
    import psycopg
    monkeypatch.setenv('MONTHLY_SECRET_KEY', 'isolated-test-signing-key-not-a-production-secret')
    monkeypatch.setenv('MONTHLY_COOKIE_SECURE', '0')
    admin, _ = acceptance.users.__wrapped__(cloud_store)
    app = Flask(__name__)
    app.testing = True
    install_security(app, cloud_store)

    @app.get('/')
    def index():
        for _ in range(3):
            with cloud_store.connect() as db:
                assert db.execute('SELECT 1').fetchone()[0] == 1
        return 'ok'

    @app.get('/failure')
    def failure():
        with cloud_store.connect() as db:
            db.execute('SELECT 1')
        raise ValueError('Synthetic request failure')

    client = app.test_client()
    acceptance.login(client)
    original = psycopg.connect
    opened = []

    def counted(*args, **kwargs):
        connection = original(*args, **kwargs)
        opened.append(connection)
        return connection

    monkeypatch.setattr(psycopg, 'connect', counted)
    for _ in range(2):
        opened.clear()
        assert client.get('/').status_code == 200
        assert len(opened) == 1 and opened[0].closed
    opened.clear()
    with pytest.raises(ValueError, match='Synthetic request failure'):
        client.get('/failure')
    assert len(opened) == 1 and opened[0].closed

    with cloud_store.connect() as db:
        db.execute('UPDATE users SET active=0 WHERE id=?', (admin['id'],))
    opened.clear()
    assert client.get('/').status_code == 302
    assert len(opened) == 1 and opened[0].closed


def test_standalone_reads_are_idle_and_recover_after_statement_errors(cloud_store):
    import psycopg
    from psycopg.pq import TransactionStatus
    connections = RequestConnections(cloud_store.database_url, cloud_store.schema)
    try:
        with connections.connect(transaction=False) as db:
            assert db.execute('SELECT 1').fetchone()[0] == 1
            connection = db.connection
            assert connection.info.transaction_status == TransactionStatus.IDLE
            with pytest.raises(psycopg.errors.DivisionByZero):
                db.execute('SELECT 1 / 0')
            assert connection.info.transaction_status == TransactionStatus.IDLE
        with connections.connect(transaction=False) as db:
            assert db.connection is connection
            assert db.execute('SELECT 2').fetchone()[0] == 2
        with pytest.raises(ValueError):
            with connections.connect() as db:
                db.execute('CREATE TABLE standalone_rollback_probe(id INTEGER)')
                raise ValueError('Roll back the write scope')
        with connections.connect(transaction=False) as db:
            assert db.execute("SELECT to_regclass('standalone_rollback_probe')").fetchone()[0] is None
    finally:
        connections.close()
