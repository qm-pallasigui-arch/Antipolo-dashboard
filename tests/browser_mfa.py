"""Isolated browser acceptance of enrollment, verification and recovery UI."""
import os
from pathlib import Path
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cryptography.fernet import Fernet
from dash import Dash
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server
import pyotp

from dashboard.monthly.security import create_user
from dashboard.monthly.store import Store
from dashboard.monthly.ui import install


def main():
    output = ROOT / '.artifacts/post-grading-20261212/mfa-screenshots'
    output.mkdir(parents=True, exist_ok=True)
    previous = os.environ.get('MONTHLY_MFA_KEY')
    os.environ['MONTHLY_MFA_KEY'] = Fernet.generate_key().decode()
    try:
        with tempfile.TemporaryDirectory(prefix='antipolo-mfa-browser-') as directory:
            store = Store(Path(directory) / 'state.sqlite3')
            create_user(store, 'synthetic-admin', 'synthetic-password-long', bootstrap=True)
            app = Dash('mfa_browser', assets_folder=str(ROOT / 'dashboard/assets'))
            install(app, store)
            server = make_server('127.0.0.1', 8074, app.server, threaded=True)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with sync_playwright() as playwright:
                    browser = playwright.chromium.launch(channel='msedge', headless=True)
                    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))

                    def login():
                        page.goto('http://127.0.0.1:8074/login')
                        page.get_by_label('Username or email').fill('synthetic-admin')
                        page.get_by_label('Password', exact=True).fill('synthetic-password-long')
                        page.get_by_role('button', name='Sign in', exact=True).click()
                        expect(page).to_have_url('http://127.0.0.1:8074/mfa')

                    def capture(name, mask=()):
                        for width in (375, 1440):
                            page.set_viewport_size({'width': width, 'height': 1000})
                            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
                            page.screenshot(path=str(output / f'{name}-{width}.png'), full_page=True, mask=list(mask))

                    login()
                    expect(page.get_by_role('heading', name='Set up two-factor authentication')).to_be_visible()
                    assert page.request.get('http://127.0.0.1:8074/_dash-layout').status == 401
                    seed = page.get_by_label('Authenticator setup key').input_value()
                    field = page.get_by_label('Authenticator code', exact=True)
                    field.focus()
                    expect(field).to_be_focused()
                    page.keyboard.press('Tab')
                    expect(page.get_by_role('button', name='Verify and enable two-factor authentication')).to_be_focused()
                    capture('enrollment', [page.locator('#mfa-setup-key')])
                    field.fill('invalid')
                    page.get_by_role('button', name='Verify and enable two-factor authentication').click()
                    expect(page.get_by_role('alert')).to_contain_text('Code not accepted')
                    capture('invalid-code', [page.locator('#mfa-setup-key')])
                    page.get_by_label('Authenticator code', exact=True).fill(pyotp.TOTP(seed).now())
                    page.get_by_role('button', name='Verify and enable two-factor authentication').click()
                    expect(page.get_by_role('heading', name='Save recovery codes')).to_be_visible()
                    recovery = page.locator('li code').first.inner_text()
                    capture('recovery-codes', [page.locator('li code')])
                    page.get_by_role('link', name='I saved my recovery codes').click()
                    expect(page.locator('#m-heading')).to_contain_text('Dashboard')
                    login()
                    expect(page.get_by_role('heading', name='Verify sign in')).to_be_visible()
                    capture('verification')
                    page.get_by_label('Authenticator or recovery code').fill(recovery)
                    page.get_by_role('button', name='Verify sign in', exact=True).click()
                    expect(page.locator('#m-heading')).to_contain_text('Dashboard')
                    login()
                    page.get_by_label('Authenticator or recovery code').fill(recovery)
                    page.get_by_role('button', name='Verify sign in', exact=True).click()
                    expect(page.get_by_role('alert')).to_contain_text('Code not accepted')
                    page.get_by_role('button', name='Cancel sign in').click()
                    expect(page).to_have_url('http://127.0.0.1:8074/login')
                    page.emulate_media(reduced_motion='reduce')
                    assert page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')
                    assert not errors, errors
                    browser.close()
            finally:
                server.shutdown()
                thread.join(timeout=5)
    finally:
        if previous is None:
            os.environ.pop('MONTHLY_MFA_KEY', None)
        else:
            os.environ['MONTHLY_MFA_KEY'] = previous
    print('PASS: mandatory enrollment, real TOTP, recovery single use, cancel, keyboard order and 375/1440 layouts; secrets masked in screenshots.')


if __name__ == '__main__':
    main()
