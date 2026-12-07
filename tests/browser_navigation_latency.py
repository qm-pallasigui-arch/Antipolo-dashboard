"""Navigation under simulated database latency and two web request slots."""
from contextlib import contextmanager
import json
import logging
from pathlib import Path
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dash import Dash
from flask import g, request
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server
from dashboard.monthly.navigation import PAGES, NAV_LABELS
from dashboard.monthly.store import Store
from dashboard.monthly.ui import install
from tests import test_monthly_system as fixtures


def main():
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    result = {'scope': 'Synthetic SQLite; 150 ms per Store connection; two callback slots. Not hosted timing.', 'pages': []}
    with tempfile.TemporaryDirectory(prefix='navigation-latency-') as directory:
        store = Store(Path(directory) / 'state.sqlite3')
        admin, _ = fixtures.users.__wrapped__(store)
        fixtures.activate(store, admin)
        app = Dash(__name__, assets_folder=str(ROOT / 'dashboard/assets'))
        slots = threading.BoundedSemaphore(2)

        @app.server.before_request
        def limit_callbacks():
            if request.path == '/_dash-update-component':
                slots.acquire()
                g.navigation_slot = True

        @app.server.teardown_request
        def release_slot(error=None):
            if g.pop('navigation_slot', False):
                slots.release()

        install(app, store)
        original = store.connect

        @contextmanager
        def delayed():
            time.sleep(.15)
            with original() as db:
                yield db
        store.connect = delayed
        server = make_server('127.0.0.1', 8076, app.server, threaded=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        errors = []
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel='msedge', headless=True)
                page = browser.new_page()
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto('http://127.0.0.1:8076/login')
                page.locator('[name=username]').fill('researcher')
                page.locator('[name=password]').fill('a-long-test-password')
                page.get_by_role('button', name='Sign in', exact=True).click()
                page.wait_for_load_state('networkidle')
                # Keep periodic traffic out of the navigation-only measurement.
                page.evaluate("dash_clientside.set_props('m-poll', {disabled:true}); dash_clientside.set_props('m-batch-poll', {disabled:true})")
                calls = []
                page.on('request', lambda r: calls.append(r.post_data_json['output'])
                        if '/_dash-update-component' in r.url else None)
                for name in PAGES[1:] + PAGES[:1]:
                    calls.clear()
                    start = time.perf_counter()
                    link = page.locator('#m-notifications-link') if name == 'Notifications' else page.locator('#m-sidebar').get_by_role('link', name=NAV_LABELS.get(name, name), exact=True)
                    link.click()
                    expect(page.locator('#m-heading h1')).to_have_text(name, timeout=15000)
                    heading_ms = round((time.perf_counter() - start) * 1000)
                    expect(page.locator('#m-content > [data-page]')).to_have_attribute('data-page', name, timeout=15000)
                    content_ms = round((time.perf_counter() - start) * 1000)
                    page.wait_for_load_state('networkidle')
                    result['pages'].append({'page': name, 'heading_ms': heading_ms, 'content_ms': content_ms, 'callbacks': len(calls), 'outputs': list(calls)})
                    assert len(calls) == 2, (name, calls)
                    assert all('m-heading' not in output and 'm-location' not in output for output in calls)
                page.go_back()
                expect(page.locator('#m-heading h1')).to_have_text('Help & About')
                expect(page.locator('#m-content > [data-page]')).to_have_attribute('data-page', 'Help & About')
                page.go_forward()
                expect(page.locator('#m-content > [data-page]')).to_have_attribute('data-page', 'Dashboard')
                page.goto('http://127.0.0.1:8076/?module=NotAPage')
                expect(page.locator('#m-heading h1')).to_have_text('Dashboard')
                expect(page.locator('#m-content > [data-page]')).to_have_attribute('data-page', 'Dashboard')
                assert not errors, errors
                browser.close()
        finally:
            server.shutdown()
    output = ROOT / sys.argv[1]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({**result, 'pages': [{k:v for k,v in p.items() if k != 'outputs'} for p in result['pages']]}))


if __name__ == '__main__':
    main()
