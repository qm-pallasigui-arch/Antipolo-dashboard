"""TOTP enrollment and verification backed by atomic, revocable challenges."""
import hashlib
import hmac
import os
import secrets
import time

import pyotp
from cryptography.fernet import Fernet, InvalidToken

from .store import require_admin

CHALLENGE_SECONDS = 300
MAX_CHALLENGE_ATTEMPTS = 5
FAILURE_WINDOW = 900
MAX_USER_FAILURES = 10


def cipher():
    key = os.environ.get('MONTHLY_MFA_KEY')
    if not key:
        return None
    if key == os.environ.get('MONTHLY_SECRET_KEY'):
        raise ValueError('Use a separate encryption key for second-factor secrets.')
    try:
        return Fernet(key.encode('ascii'))
    except (ValueError, UnicodeError):
        raise ValueError('MONTHLY_MFA_KEY must be a valid, separately stored Fernet key.') from None


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def challenge(store, db, user_id, encryption):
    token = secrets.token_urlsafe(32)
    enrolled = db.execute('SELECT user_id FROM mfa_credentials WHERE user_id=?', (user_id,)).fetchone()
    seed = None if enrolled else encryption.encrypt(pyotp.random_base32().encode()).decode()
    db.execute('DELETE FROM mfa_challenges WHERE user_id=? OR expires<=?', (user_id, time.time()))
    db.execute('INSERT INTO mfa_challenges VALUES (?,?,?,?,?)', (digest(token), user_id, time.time() + CHALLENGE_SECONDS, 0, seed))
    store.audit(user_id, 'mfa_challenge_created', db=db)
    return token


def pending(store, token):
    return store.select('SELECT c.*,u.username FROM mfa_challenges c JOIN users u ON u.id=c.user_id '
                        'WHERE c.token_hash=? AND c.expires>? AND c.attempts<? AND u.active=1',
                        (digest(token), time.time(), MAX_CHALLENGE_ATTEMPTS), one=True)


def verify(store, token, supplied, encryption):
    """Commit failures too. The database lock prevents concurrent OTP/recovery reuse."""
    error = 'Code not accepted. Use a current authenticator code or an unused recovery code.'
    with store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT c.*,u.username FROM mfa_challenges c JOIN users u ON u.id=c.user_id '
                         'WHERE c.token_hash=? AND c.expires>? AND c.attempts<? AND u.active=1',
                         (digest(token), time.time(), MAX_CHALLENGE_ATTEMPTS)).fetchone()
        if not row:
            return None, 'Verification expired or exhausted. Sign in again.', []
        user_id = row['user_id']
        db.execute('DELETE FROM mfa_failures WHERE created<?', (time.time() - FAILURE_WINDOW,))
        failures = db.execute('SELECT count(*) FROM mfa_failures WHERE user_id=?', (user_id,)).fetchone()[0]
        if failures >= MAX_USER_FAILURES:
            return None, 'Too many verification attempts. Wait 15 minutes before trying again.', []
        credential = db.execute('SELECT * FROM mfa_credentials WHERE user_id=?', (user_id,)).fetchone()
        encrypted = credential['secret'] if credential else row['enrollment_secret']
        if not encryption or not encrypted:
            return None, 'Second-factor verification is unavailable. Contact your administrator.', []
        try:
            seed = encryption.decrypt(encrypted.encode()).decode()
        except (InvalidToken, ValueError, UnicodeError):
            return None, 'Second-factor verification is unavailable. Contact your administrator.', []
        supplied = supplied.strip()
        counter = None
        if len(supplied) == 6 and supplied.isascii() and supplied.isdigit():
            totp = pyotp.TOTP(seed)
            current = int(time.time() // totp.interval)
            counter = next((n for n in (current, current - 1, current + 1)
                            if n >= 0 and hmac.compare_digest(totp.at(n * totp.interval), supplied)), None)
        valid = counter is not None and (not credential or counter > credential['last_counter'])
        if not valid and credential and len(supplied) <= 64:
            valid = bool(db.execute('DELETE FROM mfa_recovery_codes WHERE user_id=? AND code_hash=? RETURNING code_hash',
                                    (user_id, digest(supplied))).fetchone())
            if valid:
                counter = None
                store.audit(user_id, 'mfa_recovery_code_used', db=db)
        codes = []
        if not valid:
            db.execute('UPDATE mfa_challenges SET attempts=attempts+1 WHERE token_hash=?', (digest(token),))
            db.execute('INSERT INTO mfa_failures VALUES (?,?)', (user_id, time.time()))
            store.audit(user_id, 'mfa_verification_failed', db=db)
            return None, error, []
        if not credential:
            db.execute('INSERT INTO mfa_credentials VALUES (?,?,?)', (user_id, encrypted, counter))
            codes = [secrets.token_urlsafe(18) for _ in range(8)]
            db.executemany('INSERT INTO mfa_recovery_codes VALUES (?,?)', [(user_id, digest(code)) for code in codes])
            db.execute('DELETE FROM sessions WHERE user_id=?', (user_id,))
            store.audit(user_id, 'mfa_enrolled', db=db)
        elif counter is not None:
            db.execute('UPDATE mfa_credentials SET last_counter=? WHERE user_id=?', (counter, user_id))
        db.execute('DELETE FROM mfa_challenges WHERE user_id=?', (user_id,))
        db.execute('DELETE FROM mfa_failures WHERE user_id=?', (user_id,))
        # Issue the authenticated session in the same transaction as consuming the factor.
        session_token = secrets.token_hex(32)
        db.execute('INSERT INTO sessions VALUES (?,?,?)', (session_token, user_id, time.time() + 28800))
        store.audit(user_id, 'login_mfa', db=db)
        return session_token, '', codes


def reset(store, actor, user_id):
    require_admin(actor)
    if not cipher():
        raise ValueError('Configure the private second-factor encryption key before recovery.')
    if actor['id'] == user_id:
        raise ValueError('Another verified administrator must reset your second factor. Use a recovery code if available.')
    with store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if not db.execute('SELECT id FROM users WHERE id=?', (user_id,)).fetchone():
            raise ValueError('User not found.')
        for table in ('mfa_recovery_codes', 'mfa_credentials', 'mfa_challenges', 'mfa_failures', 'sessions'):
            db.execute(f'DELETE FROM {table} WHERE user_id=?', (user_id,))
        store.audit(actor['id'], 'mfa_reset', user_id, db)
        store.notify('security', 'Second factor reset', 'An administrator verified identity and reset a second factor. Enrollment is required at the next sign-in.',
                     'Security', role='admin', record_id=user_id, db=db)
