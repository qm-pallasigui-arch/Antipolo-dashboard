"""Real TOTP verification, replay/expiry, encryption and recovery contracts."""
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import os
import secrets
import time

import pyotp
import pytest
from cryptography.fernet import Fernet
from dash import Dash

from dashboard.monthly import mfa
from dashboard.monthly.security import reset_password, change_user
from dashboard.monthly.ui import install
from tests import test_monthly_system as acceptance


@pytest.fixture
def state(tmp_path, monkeypatch):
    monkeypatch.setenv('MONTHLY_MFA_KEY', Fernet.generate_key().decode())
    clock = {'now': time.time()}
    monkeypatch.setattr(mfa, 'time', SimpleNamespace(time=lambda: clock['now']))
    store = acceptance.store.__wrapped__(tmp_path)
    admin, viewer = acceptance.users.__wrapped__(store)
    app = Dash('mfa_tests')
    install(app, store)
    app.server.config['TESTING'] = True
    return store, admin, viewer, app.server.test_client(), clock


def begin(client, store):
    response = acceptance.login(client)
    assert response.location == '/mfa'
    with client.session_transaction() as session:
        assert 'token' not in session
        token = session['mfa_challenge']
    return token, mfa.pending(store, token)


def submit(client, code):
    with client.session_transaction() as session:
        csrf = session['csrf']
    return client.post('/mfa', data={'csrf': csrf, 'code': code})


def enroll(client, store, clock):
    token, pending = begin(client, store)
    seed = mfa.cipher().decrypt(pending['enrollment_secret'].encode()).decode()
    code = pyotp.TOTP(seed).at(clock['now'])
    response = submit(client, code)
    assert b'Second factor verified and enabled' in response.data
    return seed, response


def test_enrollment_requires_verified_code_encrypts_secret_and_blocks_dash(state):
    store, admin, _, client, clock = state
    token, pending = begin(client, store)
    assert client.get('/_dash-layout').status_code == 401
    assert client.get('/account').status_code == 302
    seed = mfa.cipher().decrypt(pending['enrollment_secret'].encode()).decode()
    assert seed not in pending['enrollment_secret']
    assert submit(client, 'invalid').status_code == 200
    assert not store.select('SELECT * FROM mfa_credentials')
    response = submit(client, pyotp.TOTP(seed).at(clock['now']))
    assert 'no-store' in response.headers['Cache-Control']
    assert b'Save recovery codes' in response.data
    assert len(store.select('SELECT * FROM mfa_recovery_codes')) == 8
    assert client.get('/_dash-layout').status_code == 200
    assert not mfa.pending(store, token)
    credential = store.select('SELECT * FROM mfa_credentials', one=True)
    assert credential['secret'] != seed and credential['user_id'] == admin['id']


def test_totp_replay_and_expired_codes_rejected_new_code_accepted(state):
    store, _, _, client, clock = state
    seed, _ = enroll(client, store, clock)
    begin(client, store)
    assert b'Code not accepted' in submit(client, pyotp.TOTP(seed).at(clock['now'])).data
    assert b'Code not accepted' in submit(client, pyotp.TOTP(seed).at(clock['now'] - 120)).data
    clock['now'] += 60
    assert submit(client, pyotp.TOTP(seed).at(clock['now'])).location == '/'


def test_challenge_expiry_and_cancel_and_csrf(state):
    store, _, _, client, clock = state
    token, _ = begin(client, store)
    assert client.post('/mfa', data={'code': '000000'}).status_code == 403
    clock['now'] += 301
    assert submit(client, '000000').location.startswith('/login')
    token, _ = begin(client, store)
    with client.session_transaction() as session:
        csrf = session['csrf']
    assert client.post('/mfa/cancel', data={'csrf': csrf}).location == '/login'
    assert not mfa.pending(store, token)


def test_rate_limit_persists_across_password_challenges(state):
    store, _, _, client, clock = state
    for _ in range(2):
        begin(client, store)
        for _ in range(5):
            submit(client, 'invalid')
    _, pending = begin(client, store)
    seed = mfa.cipher().decrypt(pending['enrollment_secret'].encode()).decode()
    assert b'Too many verification attempts' in submit(client, pyotp.TOTP(seed).at(clock['now'])).data
    assert client.get('/_dash-layout').status_code == 401


def test_recovery_code_single_use_and_password_required(state):
    import re
    store, _, _, client, clock = state
    _, response = enroll(client, store, clock)
    code = re.findall(rb'<code>([^<]+)</code>', response.data)[0].decode()
    hashes = store.select('SELECT code_hash FROM mfa_recovery_codes')
    assert all(row['code_hash'] != code for row in hashes)
    begin(client, store)
    assert submit(client, code).location == '/'
    begin(client, store)
    assert b'Code not accepted' in submit(client, code).data
    client.get('/mfa')
    with client.session_transaction() as session:
        session.clear()
    assert client.post('/mfa', data={'code': code}).status_code == 403


def test_atomic_concurrent_code_use(state):
    store, _, _, client, clock = state
    seed, _ = enroll(client, store, clock)
    clock['now'] += 60
    token, _ = begin(client, store)
    code = pyotp.TOTP(seed).at(clock['now'])
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: mfa.verify(store, token, code, mfa.cipher()), range(2)))
    assert sum(bool(result[0]) for result in results) == 1


@pytest.mark.parametrize('action', ['password', 'role', 'disable'])
def test_security_changes_invalidate_pending_challenges(state, action):
    store, admin, viewer, client, _ = state
    with store.connect() as db:
        token = mfa.challenge(store, db, viewer['id'], mfa.cipher())
    if action == 'password':
        reset_password(store, admin, viewer['id'], 'new-long-password')
    else:
        change_user(store, admin, viewer['id'], 'admin' if action == 'role' else 'viewer', 0 if action == 'disable' else 1)
    assert mfa.pending(store, token) is None


def test_reset_requires_admin_and_other_verified_identity_route(state):
    store, admin, viewer, client, clock = state
    enroll(client, store, clock)
    with pytest.raises(PermissionError):
        mfa.reset(store, viewer, admin['id'])
    with pytest.raises(ValueError, match='Another'):
        mfa.reset(store, admin, admin['id'])
    with client.session_transaction() as session:
        csrf = session['csrf']
    response = client.post('/account', data={'csrf': csrf, 'action': 'reset_mfa', 'user_id': viewer['id']})
    assert b'Verify the account' in response.data
    response = client.post('/account', data={'csrf': csrf, 'action': 'reset_mfa', 'user_id': viewer['id'], 'identity_verified': 'yes'})
    assert response.status_code == 302


def test_enrolled_user_cannot_bypass_missing_encryption_key(state, monkeypatch):
    store, _, _, client, clock = state
    enroll(client, store, clock)
    monkeypatch.delenv('MONTHLY_MFA_KEY')
    app = Dash('mfa_key_missing')
    install(app, store)
    response = acceptance.login(app.server.test_client())
    assert response.status_code == 503


def test_old_password_only_session_is_revoked_on_rollout(state):
    store, admin, _, client, _ = state
    with store.connect() as db:
        db.execute('INSERT INTO sessions VALUES (?,?,?)', ('old-session', admin['id'], time.time() + 300))
    with client.session_transaction() as session:
        session['token'] = 'old-session'
    assert client.get('/_dash-layout').status_code == 401
    assert not store.select('SELECT * FROM sessions WHERE token=?', ('old-session',))


def test_invalid_encryption_configuration_fails_without_echo(monkeypatch):
    monkeypatch.setenv('MONTHLY_MFA_KEY', 'invalid-private-value')
    with pytest.raises(ValueError) as exc:
        mfa.cipher()
    assert 'invalid-private-value' not in str(exc.value)


def test_encryption_key_must_be_separate_from_session_key(monkeypatch):
    key = Fernet.generate_key().decode()
    monkeypatch.setenv('MONTHLY_MFA_KEY', key)
    monkeypatch.setenv('MONTHLY_SECRET_KEY', key)
    with pytest.raises(ValueError, match='separate'):
        mfa.cipher()


def test_viewer_requires_enrollment_and_keeps_viewer_permissions(state):
    store, _, viewer, client, clock = state
    response = acceptance.login(client, 'health-user', 'another-long-password')
    assert response.location == '/mfa'
    with client.session_transaction() as session:
        token = session['mfa_challenge']
    pending = mfa.pending(store, token)
    seed = mfa.cipher().decrypt(pending['enrollment_secret'].encode()).decode()
    assert client.get('/_dash-layout').status_code == 401
    assert b'Save recovery codes' in submit(client, pyotp.TOTP(seed).at(clock['now'])).data
    assert client.get('/_dash-layout').status_code == 200
    assert client.get('/account').status_code == 403
    assert store.select('SELECT role FROM users WHERE id=?', (viewer['id'],), one=True)['role'] == 'viewer'


def test_expired_verified_session_is_denied(state):
    store, _, _, client, clock = state
    enroll(client, store, clock)
    with client.session_transaction() as session:
        token = session['token']
    with store.connect() as db:
        db.execute('UPDATE sessions SET expires=? WHERE token=?', (time.time() - 1, token))
    assert client.get('/_dash-layout').status_code == 401


def test_factor_reset_revokes_credentials_codes_challenges_and_sessions(state):
    store, admin, viewer, client, clock = state
    enroll(client, store, clock)
    # A second authorized administrator is the recovery actor; never use live accounts.
    change_user(store, admin, viewer['id'], 'admin', 1)
    other_admin = dict(viewer, role='admin')
    mfa.reset(store, other_admin, admin['id'])
    for table in ('mfa_credentials', 'mfa_recovery_codes', 'mfa_challenges', 'mfa_failures', 'sessions'):
        assert not store.select(f'SELECT * FROM {table} WHERE user_id=?', (admin['id'],))
    assert client.get('/_dash-layout').status_code == 401
    _, pending = begin(client, store)
    assert pending['enrollment_secret']


@pytest.mark.parametrize('backend', ['sqlite', 'postgres'])
def test_reopened_factor_state_and_atomic_recovery(backend, tmp_path, monkeypatch):
    """Same replay/recovery contract locally and on opt-in disposable staging."""
    from dashboard.monthly.store import Store
    url = os.environ.get('TEST_SUPABASE_DATABASE_URL') if backend == 'postgres' else None
    if backend == 'postgres' and not url:
        pytest.skip('Dedicated PostgreSQL MFA test connection not configured')
    schema = 'antipolo_test_' + secrets.token_hex(8)
    monkeypatch.setenv('MONTHLY_DATABASE_SCHEMA', schema)
    monkeypatch.setenv('MONTHLY_MFA_KEY', Fernet.generate_key().decode())
    clock = {'now': time.time()}
    monkeypatch.setattr(mfa, 'time', SimpleNamespace(time=lambda: clock['now']))
    try:
        store = Store(tmp_path / 'factor.sqlite3', database_url=url)
        admin, _ = acceptance.users.__wrapped__(store)
        with store.connect() as db:
            token = mfa.challenge(store, db, admin['id'], mfa.cipher())
        pending = mfa.pending(store, token)
        seed = mfa.cipher().decrypt(pending['enrollment_secret'].encode()).decode()
        code = pyotp.TOTP(seed).at(clock['now'])
        authenticated, error, codes = mfa.verify(store, token, code, mfa.cipher())
        assert authenticated and not error and len(codes) == 8
        reopened = Store(store.path, database_url=url)
        with reopened.connect() as db:
            token = mfa.challenge(reopened, db, admin['id'], mfa.cipher())
        assert not mfa.verify(reopened, token, code, mfa.cipher())[0]
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda _: mfa.verify(reopened, token, codes[0], mfa.cipher()), range(2)))
        assert sum(bool(result[0]) for result in results) == 1
        assert len(reopened.select('SELECT * FROM mfa_recovery_codes')) == 7
        with reopened.connect() as db:
            token = mfa.challenge(reopened, db, admin['id'], mfa.cipher())
        assert not mfa.verify(reopened, token, codes[0], mfa.cipher())[0]
        assert reopened.select('SELECT secret FROM mfa_credentials', one=True)['secret'] != seed
    finally:
        if url:
            import psycopg
            from psycopg import sql
            assert schema.startswith('antipolo_test_') and len(schema) == 30
            with psycopg.connect(url, sslmode='require', connect_timeout=15) as db:
                db.execute(sql.SQL('DROP SCHEMA IF EXISTS {} CASCADE').format(sql.Identifier(schema)))
