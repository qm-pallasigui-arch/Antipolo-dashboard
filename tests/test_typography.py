"""Font delivery must work before login without exposing application files."""
import base64
import re

from flask import Flask

from dashboard.monthly.security import install_security
from dashboard.monthly.store import Store
from dashboard.monthly.typography import FONT_DIRECTORY, FONT_FILES, report_font_faces


def test_public_fonts_are_cacheable_and_do_not_read_sessions(tmp_path, monkeypatch):
    monkeypatch.delenv('MONTHLY_DATABASE_URL', raising=False)
    store = Store(tmp_path / 'fonts.sqlite3')
    server = Flask(__name__)
    install_security(server, store)
    client = server.test_client()
    with client.session_transaction() as session:
        session['token'] = 'expired-token'

    def unexpected_query(*args, **kwargs):
        raise AssertionError('Font delivery must not read user data.')
    monkeypatch.setattr(store, 'select', unexpected_query)
    for filename in FONT_FILES.values():
        response = client.get('/monthly-fonts/' + filename)
        assert response.status_code == 200
        assert response.mimetype == 'font/otf'
        assert response.data == (FONT_DIRECTORY / filename).read_bytes()
        assert response.cache_control.max_age == 86400
        assert client.get('/monthly-fonts/' + filename,
                          headers={'If-None-Match': response.headers['ETag']}).status_code == 304

    with client.session_transaction() as session:
        session.clear()
    assert client.get('/monthly-fonts/README.txt').status_code != 200
    assert client.get('/monthly-fonts/../../.env').status_code != 200
    assert client.get('/_dash-layout').status_code == 401
    assert client.get('/account').status_code == 302


def test_offline_report_fonts_preserve_the_supplied_font_bytes():
    encoded = re.findall(r'data:font/otf;base64,([A-Za-z0-9+/=]+)', report_font_faces())
    assert len(encoded) == len(FONT_FILES)
    for payload, filename in zip(encoded, FONT_FILES.values()):
        assert base64.b64decode(payload) == (FONT_DIRECTORY / filename).read_bytes()
