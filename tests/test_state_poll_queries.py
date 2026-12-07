"""Single-query polling preserves token shape and per-user unread counts."""
from contextlib import contextmanager

from dashboard.monthly.store import Store


def reference_token(store, user):
    with store.connect() as db:
        active = db.execute("SELECT id FROM datasets WHERE state='active'").fetchone()
        audit = db.execute('SELECT MAX(id) FROM audit').fetchone()[0]
        notification = db.execute('SELECT MAX(id) FROM notifications').fetchone()[0]
    return [active[0] if active else None, audit, notification, store.unread_count(user)]


def test_poll_batches_empty_and_populated_reads_without_decoding_payloads(tmp_path, monkeypatch):
    store = Store(tmp_path / 'synthetic.sqlite3')
    admin = {'id': 1, 'role': 'admin', 'active': 1}
    viewer = {'id': 2, 'role': 'viewer', 'active': 1}
    assert store.state_token(admin) == [None, None, None, 0]
    store.notify('dataset', 'Public', 'Visible to both', 'Data & Quality')
    store.notify('security', 'Admin', 'Admin only', 'Security', role='admin')
    store.notify('report', 'Viewer', 'Viewer only', 'Reports', user_id=2)
    store.notify('report', 'Other', 'Another user', 'Reports', user_id=3)
    store.notify('report', 'Mismatch', 'Wrong role despite matching user', 'Reports', role='admin', user_id=2)
    with store.connect() as db:
        db.execute('INSERT INTO datasets(id,signature,payload,state,uploaded_at,uploader) VALUES (?,?,?,?,?,?)',
                   ('active-id', 'signature', 'not-json', 'active', '2026-01-01', 1))
        db.execute('INSERT INTO audit(user_id,action) VALUES (?,?)', (1, 'synthetic'))
    expected = {u['id']: reference_token(store, u) for u in (admin, viewer)}
    original = store.connect
    queries, scopes = [], []
    @contextmanager
    def connect():
        scopes.append(1)
        with original() as db:
            db.set_trace_callback(lambda sql: queries.append(sql) if sql.lstrip().startswith('SELECT') else None)
            yield db
    monkeypatch.setattr(store, 'connect', connect)
    for user in (admin, viewer):
        queries.clear()
        scopes.clear()
        assert store.state_token(user) == expected[user['id']]
        assert len(queries) == len(scopes) == 1
        assert expected[user['id']][0] == 'active-id'
        assert expected[user['id']][-1] == 2


def test_poll_detects_reads_audit_and_active_dataset_changes(tmp_path):
    store = Store(tmp_path / 'synthetic.sqlite3')
    user = {'id': 2, 'role': 'viewer', 'active': 1}
    store.notify('report', 'Ready', 'Report', 'Reports', user_id=2)
    initial = store.state_token(user)
    assert store.state_token(user) == initial
    store.mark_read(user)
    read = store.state_token(user)
    assert read[:3] == initial[:3] and read[-1] == 0
    with store.connect() as db:
        db.execute('INSERT INTO audit(user_id,action) VALUES (?,?)', (1, 'synthetic'))
    audited = store.state_token(user)
    assert audited != read and audited == reference_token(store, user)
    with store.connect() as db:
        db.execute('INSERT INTO datasets(id,signature,payload,state,uploaded_at,uploader) VALUES (?,?,?,?,?,?)',
                   ('new', 'signature', 'not-json', 'active', '2026-01-01', 1))
    assert store.state_token(user)[0] == 'new'
    with store.connect() as db:
        db.execute("UPDATE datasets SET state='retired' WHERE id='new'")
    assert store.state_token(user)[0] is None
