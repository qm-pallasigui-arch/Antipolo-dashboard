"""Measure navigation after private manual login; save timing metadata only."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import statistics
import sys
import time
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from playwright.sync_api import expect, sync_playwright
from dashboard.monthly.navigation import NAV_LABELS, PAGES

DEFAULT_URL = 'https://antipolo-dashboard-v3fv.onrender.com'


def measure_navigation(page, rounds=3):
    """Only follow section links; never trigger data-changing application controls."""
    samples = []
    callback_requests = []
    errors = []

    def on_request(request):
        if urlsplit(request.url).path == '/_dash-update-component':
            callback_requests.append(time.perf_counter())

    def on_response(response):
        if urlsplit(response.url).path == '/_dash-update-component' and response.status >= 400:
            errors.append({'kind': 'callback_http_error', 'status': response.status})

    def on_page_error(_):
        # Error strings can contain page data. Persist only their count.
        errors.append({'kind': 'browser_error'})

    page.on('request', on_request)
    page.on('response', on_response)
    page.on('pageerror', on_page_error)
    try:
        expect(page.locator('#m-content > [data-page]')).to_have_attribute('data-page', 'Dashboard', timeout=60000)
        for cycle in range(1, rounds + 1):
            for name in PAGES[1:] + PAGES[:1]:
                link = (page.locator('#m-notifications-link') if name == 'Notifications'
                        else page.locator('#m-sidebar').get_by_role('link', name=NAV_LABELS.get(name, name), exact=True))
                start = time.perf_counter()
                error_start = len(errors)
                callback_start = len(callback_requests)
                sample = {'round': cycle, 'page': name, 'status': 'failed'}
                stage = 'click'
                try:
                    link.click(timeout=10000)
                    stage = 'heading'
                    expect(page.locator('#m-heading h1')).to_have_text(name, timeout=60000)
                    sample['heading_ms'] = round((time.perf_counter() - start) * 1000)
                    stage = 'page_content'
                    expect(page.locator('#m-content > [data-page]')).to_have_attribute('data-page', name, timeout=60000)
                    stage = 'loading_complete'
                    page.wait_for_function("""() => {
                        const content = document.getElementById('m-content');
                        return content && content.getAttribute('data-dash-is-loading') !== 'true'
                            && !content.querySelector('[data-dash-is-loading="true"]');
                    }""", timeout=60000)
                    page.evaluate('() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))')
                    sample['content_ready_ms'] = round((time.perf_counter() - start) * 1000)
                    sample['status'] = 'passed' if len(errors) == error_start else 'error_observed'
                except Exception:
                    # Playwright exceptions may embed DOM text: never serialize them.
                    sample['failure'] = 'Navigation did not reach the expected ready state.'
                    sample['failure_stage'] = stage
                sample['callbacks_started_during_navigation'] = len(callback_requests) - callback_start
                sample['errors_during_navigation'] = len(errors) - error_start
                sample['error_details'] = errors[error_start:]
                samples.append(sample)
                if sample['status'] != 'passed':
                    return samples
                page.wait_for_timeout(500)
    finally:
        page.remove_listener('request', on_request)
        page.remove_listener('response', on_response)
        page.remove_listener('pageerror', on_page_error)
    return samples


def summarize(samples):
    summary = []
    for name in PAGES:
        rows = [row for row in samples if row['page'] == name]
        passed = [row for row in rows if row['status'] == 'passed']
        entry = {'page': name, 'samples': len(rows), 'passed': len(passed)}
        for metric in ('heading_ms', 'content_ready_ms'):
            values = [row[metric] for row in passed]
            if values:
                entry[metric + '_median'] = statistics.median(values)
                entry[metric + '_max'] = max(values)
        summary.append(entry)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default=DEFAULT_URL, help='Existing Render URL or a local synthetic test server.')
    parser.add_argument('--role', choices=('admin', 'viewer'), required=True, help='Label for the account you will sign in with; not a permission override.')
    parser.add_argument('--rounds', type=int, choices=range(1, 11), default=3)
    parser.add_argument('--output', type=Path, required=True, help='New JSON file under .artifacts/.')
    args = parser.parse_args()
    url = args.url.rstrip('/')
    parsed = urlsplit(url)
    local = parsed.scheme == 'http' and parsed.hostname in ('127.0.0.1', 'localhost')
    if (url != DEFAULT_URL and not local) or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path:
        parser.error('Use the existing Render origin or a localhost HTTP origin without credentials, paths or query parameters.')
    output = args.output.resolve()
    if not output.is_relative_to((ROOT / '.artifacts').resolve()) or output.exists():
        parser.error('Choose a new output file under this project\'s .artifacts directory.')
    report = {
        'date': datetime.now(ZoneInfo('Asia/Manila')).isoformat(),
        'origin': url,
        'role_label': args.role,
        'rounds_requested': args.rounds,
        'scope': 'Single desktop browser, sequential navigation, normal polling enabled; no concurrent load test.',
        'timing_definition': 'Playwright click initiation to heading/expected content DOM ready plus two animation frames; not guaranteed final Plotly paint.',
        'first_request_state': 'Unknown; initial login-page latency does not prove a cold start.',
        'callback_count_scope': 'Requests starting during each navigation, including coincident normal polling; not comparable to polling-disabled baseline counts.',
        'samples': [],
    }
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', headless=False)
        stage = 'browser_page'
        try:
            page = browser.new_page(viewport={'width': 1440, 'height': 1000})
            start = time.perf_counter()
            stage = 'login_request'
            response = page.goto(url + '/login', wait_until='domcontentloaded', timeout=90000)
            report['initial_login_http_status'] = response.status if response else None
            stage = 'login_form'
            expect(page.locator('#login-password')).to_be_visible(timeout=30000)
            report['initial_login_page_ms'] = round((time.perf_counter() - start) * 1000)
            print('Sign in privately in the opened Edge window. Stay on Dashboard.')
            print('No credentials, cookies, screenshots or page contents will be saved.')
            stage = 'manual_sign_in'
            input('Once Dashboard is loaded, return here and press Enter to start navigation: ')
            stage = 'navigation'
            report['samples'] = measure_navigation(page, args.rounds)
            if args.role == 'admin' and all(row['status'] == 'passed' for row in report['samples']):
                # This GET only displays account management; no forms are submitted.
                stage = 'account_page'
                start = time.perf_counter()
                response = page.goto(url + '/account', wait_until='load', timeout=60000)
                report['account_page'] = {
                    'status': response.status if response else None,
                    'elapsed_ms': round((time.perf_counter() - start) * 1000),
                    'expected_page': urlsplit(page.url).path == '/account',
                }
        except Exception as exc:
            report['run_error'] = 'Browser or sign-in preparation failed; check the visible application and rerun with a new output file.'
            # Never persist exception text, response bodies, credentials or URLs.
            report['failure_stage'] = stage
            report['error_type'] = type(exc).__name__
            print(f'Measurement stopped at {stage} ({type(exc).__name__}).')
        finally:
            browser.close()
    report['summary'] = summarize(report['samples'])
    report['complete'] = (len(report['samples']) == args.rounds * len(PAGES)
                          and all(row['status'] == 'passed' for row in report['samples'])
                          and 'run_error' not in report
                          and (args.role != 'admin' or (report.get('account_page', {}).get('status') == 200
                                                      and report.get('account_page', {}).get('expected_page'))))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as handle:
        json.dump(report, handle, indent=2)
    print(f"Timing report saved: {output}. Complete: {report['complete']}")
    return 0 if report['complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
