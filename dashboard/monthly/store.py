"""Transactional monthly state; never shares tables or caches with legacy data."""
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from .domain import DataError, now, parse_upload
from .data_quality import refresh_dataset
from .forecasting.config import prototype_mode, load_prototype_config
from .repositories.forecast_repository import ForecastRepository
from .repositories.database import postgres_connection, initialize_schema, RequestConnections


class Store:
    def __init__(self, path=None, *, model_config=None, is_prototype=None, database_url=None):
        self.is_prototype = prototype_mode() if is_prototype is None else is_prototype
        self.model_config = model_config or load_prototype_config()
        self.path = Path(path or os.environ.get('MONTHLY_DB', '.monthly/state.sqlite3'))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.database_url = database_url or (os.environ.get('MONTHLY_DATABASE_URL') if path is None else None)
        self.schema = os.environ.get('MONTHLY_DATABASE_SCHEMA', 'antipolo_app')
        if self.database_url:
            initialize_schema(self.database_url, self.schema)
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL, role TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1);
                CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS login_failures(username TEXT, created REAL);
                CREATE TABLE IF NOT EXISTS datasets(id TEXT PRIMARY KEY, signature TEXT NOT NULL, payload TEXT NOT NULL,
                    state TEXT NOT NULL, uploader INTEGER NOT NULL, uploaded_at TEXT NOT NULL, activated_at TEXT, raw BLOB);
                CREATE UNIQUE INDEX IF NOT EXISTS one_active ON datasets(state) WHERE state='active';
                CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY, type TEXT, title TEXT, message TEXT,
                    severity TEXT, created_at TEXT, role_target TEXT, user_id INTEGER, related_module TEXT, related_record_id TEXT);
                CREATE TABLE IF NOT EXISTS notification_reads(notification_id INTEGER, user_id INTEGER, read_at TEXT,
                    PRIMARY KEY(notification_id,user_id));
                CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, user_id INTEGER, action TEXT, record_id TEXT, created_at TEXT);
                CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, signature TEXT, user_id INTEGER, note TEXT, created_at TEXT);
                CREATE TABLE IF NOT EXISTS forecasts(id TEXT PRIMARY KEY, signature TEXT, block TEXT, status TEXT, payload TEXT, created_at TEXT);
                CREATE TABLE IF NOT EXISTS forecast_values(forecast_run_id TEXT NOT NULL REFERENCES forecasts(id),
                    forecast_month TEXT NOT NULL, forecast_value REAL NOT NULL CHECK(forecast_value >= 0),
                    prophet_value REAL, PRIMARY KEY(forecast_run_id,forecast_month));
                CREATE TABLE IF NOT EXISTS forecast_batches(slot TEXT PRIMARY KEY, id TEXT NOT NULL,
                    heartbeat REAL NOT NULL, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS forecast_batch_history(id TEXT PRIMARY KEY, slot TEXT NOT NULL,
                    started REAL NOT NULL, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS rankings(id TEXT PRIMARY KEY, signature TEXT, payload TEXT, created_at TEXT);
                CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY, signature TEXT, block TEXT, user_id INTEGER, payload TEXT, created_at TEXT);
                CREATE TABLE IF NOT EXISTS mfa_credentials(user_id INTEGER NOT NULL PRIMARY KEY REFERENCES users(id),
                    secret TEXT NOT NULL, last_counter INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS mfa_challenges(token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
                    expires REAL NOT NULL, attempts INTEGER NOT NULL CHECK(attempts>=0), enrollment_secret TEXT);
                CREATE TABLE IF NOT EXISTS mfa_recovery_codes(user_id INTEGER NOT NULL REFERENCES users(id), code_hash TEXT NOT NULL,
                    PRIMARY KEY(user_id,code_hash));
                CREATE TABLE IF NOT EXISTS mfa_failures(user_id INTEGER NOT NULL REFERENCES users(id), created REAL NOT NULL);
                CREATE INDEX IF NOT EXISTS mfa_challenges_user ON mfa_challenges(user_id);
                CREATE INDEX IF NOT EXISTS mfa_failures_user ON mfa_failures(user_id,created);
                CREATE INDEX IF NOT EXISTS forecasts_lookup ON forecasts(signature,block,status,created_at DESC);
                CREATE INDEX IF NOT EXISTS datasets_pending ON datasets(state,uploaded_at DESC);
                CREATE INDEX IF NOT EXISTS rankings_lookup ON rankings(signature,created_at DESC);
            ''')

    @contextmanager
    def connect(self):
        if self.database_url:
            connections = self._request_connections()
            connection = connections.connect() if connections else postgres_connection(self.database_url, self.schema)
            with connection as db:
                yield db
            return
        db = sqlite3.connect(self.path, timeout=30)
        db.execute('PRAGMA foreign_keys=ON')
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def _request_connections(self):
        from flask import g, has_request_context
        requests = getattr(g, 'monthly_connections', None) if has_request_context() else None
        if not self.database_url or requests is None:
            return None
        # The security layer owns cleanup, including rejected requests.
        key = (self.database_url, self.schema)
        if key not in requests:
            requests[key] = RequestConnections(*key)
        return requests[key]

    def select(self, statement, parameters=(), *, one=False):
        """Execute one trusted SELECT; never use this for writes or locked reads.

        HTTP PostgreSQL reads avoid separate BEGIN/COMMIT network exchanges.
        Rows are consumed before releasing the connection. No result is cached.
        Local, worker and other non-request callers retain their existing path.
        """
        if statement.split(None, 1)[:1] != ['SELECT'] or ';' in statement:
            raise ValueError('select() requires one SELECT statement.')
        connections = self._request_connections()
        scope = connections.connect(transaction=False) if connections else self.connect()
        with scope as db:
            cursor = db.execute(statement, parameters)
            return cursor.fetchone() if one else cursor.fetchall()

    def audit(self, user_id, action, record_id='', db=None):
        if db is None:
            with self.connect() as connection:
                return self.audit(user_id, action, record_id, connection)
        db.execute('INSERT INTO audit(user_id,action,record_id,created_at) VALUES (?,?,?,?)', (user_id, action, str(record_id), now()))

    def notify(self, kind, title, message, module, *, role=None, user_id=None, record_id='', severity='info', db=None):
        if db is None:
            with self.connect() as connection:
                return self.notify(kind, title, message, module, role=role, user_id=user_id, record_id=record_id, severity=severity, db=connection)
        db.execute('''INSERT INTO notifications(type,title,message,severity,created_at,role_target,user_id,related_module,related_record_id)
                      VALUES (?,?,?,?,?,?,?,?,?)''', (kind, title, message, severity, now(), role, user_id, module, str(record_id)))

    def notifications(self, user):
        return [dict(r) for r in self.select('''SELECT n.*, r.read_at FROM notifications n LEFT JOIN notification_reads r
                ON n.id=r.notification_id AND r.user_id=? WHERE (n.role_target IS NULL OR n.role_target=?)
                AND (n.user_id IS NULL OR n.user_id=?) ORDER BY n.id DESC''', (user['id'], user['role'], user['id']))]

    def notification_context(self, visible):
        """Batch details for server-selected, audience-filtered notification rows.

        Maps live only for this rendering operation; no cross-request cache.
        """
        references = {n['related_record_id'] for n in visible
                      if n['type'] == 'forecast' and n.get('related_record_id')}
        user_ids = {int(n['message'][8:]) for n in visible if n['type'] == 'security'
                    and (n['message'] or '').startswith('Account ') and n['message'][8:].isdigit()}
        if not references and not user_ids:
            return {}, {}
        with self.connect() as db:
            def lookup(query, identities):
                values = sorted(identities)
                rows = {}
                # Bound parameter counts for both SQLite and PostgreSQL. Values
                # are bound parameters; only placeholder punctuation is composed.
                for start in range(0, len(values), 400):
                    batch = values[start:start + 400]
                    placeholders = ','.join('?' for _ in batch)
                    rows.update((row[0], row[1]) for row in db.execute(query + '(' + placeholders + ')', batch))
                return rows

            forecasts = lookup('SELECT id,payload FROM forecasts WHERE id IN ', references)
            rankings = lookup('SELECT id,payload FROM rankings WHERE id IN ', references - forecasts.keys())
            usernames = lookup('SELECT id,username FROM users WHERE id IN ', user_ids)
        results = {ref: (json.loads(payload), False) for ref, payload in forecasts.items()}
        results.update({ref: (json.loads(payload), True) for ref, payload in rankings.items()})
        return results, usernames

    def unread_count(self, user):
        return self.select('''SELECT COUNT(*) FROM notifications n WHERE
                (n.role_target IS NULL OR n.role_target=?) AND (n.user_id IS NULL OR n.user_id=?)
                AND NOT EXISTS (SELECT 1 FROM notification_reads r WHERE r.notification_id=n.id AND r.user_id=?)''',
                (user['role'], user['id'], user['id']), one=True)[0]

    def state_token(self, user):
        """Small, cross-process change signal; no dataset/model payload decoding."""
        row = self.select('''SELECT
                (SELECT id FROM datasets WHERE state='active') AS active_id,
                (SELECT MAX(id) FROM audit) AS audit_id,
                (SELECT MAX(id) FROM notifications) AS notification_id,
                (SELECT COUNT(*) FROM notifications n WHERE
                    (n.role_target IS NULL OR n.role_target=?) AND (n.user_id IS NULL OR n.user_id=?)
                    AND NOT EXISTS (SELECT 1 FROM notification_reads r WHERE r.notification_id=n.id AND r.user_id=?)) AS unread''',
                (user['role'], user['id'], user['id']), one=True)
        return [row[i] for i in range(4)]

    def mark_read(self, user, notification_ids=None):
        visible = self.notifications(user)
        if notification_ids is not None:
            selected = set(notification_ids)
            visible = [r for r in visible if r['id'] in selected]
        with self.connect() as db:
            db.executemany('INSERT OR IGNORE INTO notification_reads VALUES (?,?,?)', [(r['id'], user['id'], now()) for r in visible])

    def active(self):
        row = self.select("SELECT payload FROM datasets WHERE state='active'", one=True)
        return refresh_dataset(json.loads(row[0])) if row else None

    def candidate(self, candidate_id):
        row = self.select("SELECT payload FROM datasets WHERE id=? AND state='pending'", (candidate_id,), one=True)
        return refresh_dataset(json.loads(row[0])) if row else None

    def pending(self):
        return [dict(id=r['id'], uploaded_at=r['uploaded_at'], source_file=json.loads(r['payload'])['source_file'])
                for r in self.select("SELECT id,uploaded_at,payload FROM datasets WHERE state='pending' ORDER BY uploaded_at DESC")]

    def stage(self, user, raw, filename):
        require_admin(user)
        try:
            dataset = refresh_dataset(parse_upload(raw, Path(filename).name))
        except DataError as exc:
            self.notify('data_quality', 'Dataset validation failed', str(exc), 'Data & Quality', role='admin', severity='error')
            self.audit(user['id'], 'dataset_validation_failed')
            raise
        candidate_id = secrets.token_hex(16)
        dataset['candidate_id'] = candidate_id
        dataset['uploader'] = user['username']
        with self.connect() as db:
            db.execute('INSERT INTO datasets VALUES (?,?,?,?,?,?,?,?)', (candidate_id, dataset['dataset_signature'],
                json.dumps(dataset), 'pending', user['id'], now(), None, raw))
            self.audit(user['id'], 'dataset_upload', candidate_id, db)
        return dataset

    def discard(self, user, candidate_id, state='cancelled'):
        require_admin(user)
        if state not in ('cancelled', 'rejected'):
            raise DataError('Invalid candidate decision.')
        with self.connect() as db:
            db.execute("UPDATE datasets SET state=? WHERE id=? AND state='pending'", (state, candidate_id))
            self.audit(user['id'], 'dataset_' + state, candidate_id, db)

    def activate(self, user, candidate_id):
        require_admin(user)
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute("SELECT payload FROM datasets WHERE id=? AND state='pending'", (candidate_id,)).fetchone()
            if not row:
                raise DataError('Pending candidate not found. Review the candidate before activation.')
            dataset = refresh_dataset(json.loads(row[0]))
            dataset['activated_at'] = now()
            db.execute("UPDATE datasets SET state='retired' WHERE state='active'")
            db.execute("UPDATE datasets SET state='active',activated_at=?,payload=? WHERE id=?", (now(), json.dumps(dataset), candidate_id))
            self.audit(user['id'], 'dataset_activation', candidate_id, db)
            self.notify('dataset', 'Dataset activated', dataset['source_file'], 'Data & Quality', record_id=dataset['dataset_signature'], db=db)
            self.notify('data_quality', 'Reporting coverage warnings', '\n'.join(dataset['warnings']), 'Data & Quality', db=db)
            for block in dataset['blocks']:
                self.notify('data_quality', block['icd10_block'] + ' — Reporting coverage',
                            block['coverage_summary'], 'Disease Trends', record_id=block['icd10_block'], db=db)
        return dataset

    def add_note(self, user, text):
        require_admin(user)
        dataset = self.active()
        if not dataset or not text or not text.strip():
            raise DataError('An active dataset and a nonempty source annotation are required.')
        with self.connect() as db:
            db.execute('INSERT INTO notes(signature,user_id,note,created_at) VALUES (?,?,?,?)',
                       (dataset['dataset_signature'], user['id'], text.strip()[:4000], now()))
            self.audit(user['id'], 'source_annotation', dataset['dataset_signature'], db)

    def notes(self, signature):
        return [dict(r) for r in self.select('SELECT note,created_at,user_id FROM notes WHERE signature=?', (signature,))]

    def latest_forecast(self, signature, block):
        return ForecastRepository(self).latest(signature, block)

    def latest_model_run(self, signature, block):
        return ForecastRepository(self).latest_attempt(signature, block)

    def latest_model_runs(self, signature, blocks):
        return ForecastRepository(self).latest_attempts(signature, blocks)


def require_admin(user):
    if not user or not user.get('active') or user.get('role') != 'admin':
        raise PermissionError('Administrator / Researcher permission required.')
