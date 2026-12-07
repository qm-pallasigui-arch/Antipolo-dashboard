"""Single-statement reads keep request cleanup and fresh authorization."""
from contextlib import contextmanager
import sqlite3

from flask import Flask
import pytest

from dashboard.monthly.security import install_security
from dashboard.monthly.store import Store
from tests import test_monthly_system as fixtures


def test_select_preserves_rows_parameters_empty_results_and_rejects_writes(tmp_path):
    store = Store(tmp_path / 'state.sqlite3')
    assert store.select('SELECT ? AS value', ('safe; parameter',), one=True)['value'] == 'safe; parameter'
    assert store.select('SELECT id FROM users') == []
    assert store.select('SELECT id FROM users', one=True) is None
    for sql in ('DELETE FROM users', 'SELECT 1; DELETE FROM users', ''):
        with pytest.raises(ValueError, match='one SELECT'):
            store.select(sql)
    with pytest.raises(ValueError):
        with store.connect() as db:
            db.execute("INSERT INTO notes(note) VALUES ('rolled back')")
            raise ValueError('Synthetic rollback')
    assert store.select('SELECT note FROM notes') == []


def test_http_reads_use_statement_scope_and_recheck_disabled_user(tmp_path, monkeypatch):
    store = Store(tmp_path / 'state.sqlite3')
    admin, _ = fixtures.users.__wrapped__(store)
    app = Flask(__name__)
    app.testing = True
    install_security(app, store)

    @app.get('/')
    def index():
        assert store.select('SELECT 1', one=True)[0] == 1
        assert store.select('SELECT 2', one=True)[0] == 2
        return 'ok'

    @app.get('/failure')
    def failure():
        store.select('SELECT 1', one=True)
        raise ValueError('Synthetic route failure')

    client = app.test_client()
    fixtures.login(client)
    managers = []

    class Connections:
        def __init__(self, *args):
            self.scopes = []
            self.closed = False
            managers.append(self)

        @contextmanager
        def connect(self, *, transaction=True):
            self.scopes.append(transaction)
            with sqlite3.connect(store.path) as db:
                db.row_factory = sqlite3.Row
                yield db

        def close(self):
            self.closed = True

    monkeypatch.setattr('dashboard.monthly.store.RequestConnections', Connections)
    store.database_url = 'synthetic-transport'
    for _ in range(2):
        assert client.get('/').status_code == 200
        assert managers[-1].scopes == [False, False, False]
        assert managers[-1].closed
    assert len(managers) == 2  # transport never shared across requests
    with pytest.raises(ValueError, match='Synthetic route failure'):
        client.get('/failure')
    assert managers[-1].closed
    with sqlite3.connect(store.path) as db:
        db.execute('UPDATE users SET active=0 WHERE id=?', (admin['id'],))
    assert client.get('/').status_code == 302
    assert managers[-1].scopes == [False] and managers[-1].closed
