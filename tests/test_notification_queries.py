"""Notification batching preserves audience, grouping, filters and query bounds."""
from contextlib import contextmanager
import json
import math

import pytest

from dashboard.monthly.security import create_user
from dashboard.monthly.store import Store
from dashboard.monthly.views import filtered_notifications, notification_events, page_content


@pytest.fixture
def setup(tmp_path):
    store = Store(tmp_path / 'state.sqlite3')
    uid = create_user(store, 'researcher', 'synthetic-long-password', bootstrap=True)
    return store, {'id': uid, 'role': 'admin', 'active': 1}


def trace_reads(store, monkeypatch):
    queries = []
    original = store.connect

    @contextmanager
    def connect():
        with original() as db:
            db.set_trace_callback(lambda sql: queries.append(sql) if sql.lstrip().upper().startswith('SELECT') else None)
            yield db
    monkeypatch.setattr(store, 'connect', connect)
    return queries


@pytest.mark.parametrize('count,distinct', [(1, False), (50, False), (50, True), (401, True)])
def test_page_batches_result_queries_without_losing_notices(setup, monkeypatch, count, distinct):
    store, user = setup
    identities = [f'legacy-{i}' for i in range(count if distinct else 1)]
    with store.connect() as db:
        db.executemany('INSERT INTO forecasts VALUES (?,?,?,?,?,?)',
                       [(ref, 'synthetic', 'A00-A09', 'hybrid_completed', '{}', '2026-01-01') for ref in identities])
        for i in range(count):
            store.notify('forecast', f'Notice {i}', 'Original notice.', 'Forecasting',
                         record_id=identities[i if distinct else 0], db=db)
    queries = trace_reads(store, monkeypatch)
    content = page_content(store, user, 'Notifications', None, None)
    # One audience read, then bounded batches of unique forecast references.
    assert len(queries) == 1 + math.ceil(len(identities) / 400)
    from plotly.utils import PlotlyJSONEncoder
    rendered = json.dumps(content, cls=PlotlyJSONEncoder)
    assert rendered.count('Original notice.') == count


def test_context_preserves_forecast_precedence_ranking_fallback_and_missing_records(setup):
    store, user = setup
    forecast = {'forecast_run_group_id': 'group', 'icd10_block': 'A00-A09', 'forecast_status': 'hybrid_completed'}
    ranking = {'forecast_run_group_id': 'group', 'rankings': [{'icd10_block': 'A00-A09'}], 'failed_blocks': ['A15-A19']}
    with store.connect() as db:
        db.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,?)', ('both', 'synthetic', 'A00-A09', 'hybrid_completed', json.dumps(forecast), '2026-01-01'))
        for ref in ('both', 'ranking-only'):
            db.execute('INSERT INTO rankings VALUES (?,?,?,?)', (ref, 'synthetic', json.dumps(ranking), '2026-01-01'))
    for ref in ('both', 'ranking-only', 'missing'):
        store.notify('forecast', ref, 'Saved original notice.', 'Forecasting', record_id=ref)
    visible = [n for n in store.notifications(user) if n['type'] == 'forecast']
    results, _ = store.notification_context(visible)
    assert results['both'] == (forecast, False)
    assert results['ranking-only'] == (ranking, True)
    assert 'missing' not in results
    events = notification_events(store, user, visible)
    assert len(events) == 2
    assert events[0]['title'] == 'missing' and events[0]['message'] == 'Saved original notice.'
    assert 'Completed blocks: A00-A09' in events[1]['message']
    assert 'A15-A19' in events[1]['message']


def test_filtered_coverage_keeps_activation_context_and_unread_state(setup):
    store, user = setup
    store.notify('dataset', 'Dataset activated', 'Activation.', 'Data & Quality')
    store.notify('data_quality', 'Reporting coverage A', 'First.', 'Data & Quality')
    first = store.notifications(user)[0]['id']
    store.mark_read(user, [first])
    store.notify('data_quality', 'Reporting coverage B', 'Second.', 'Data & Quality')
    audience = store.notifications(user)
    visible = filtered_notifications(store, user, kind='data_quality', notifications=audience)
    events = notification_events(store, user, visible, audience=audience)
    assert len(events) == 1 and events[0]['title'] == 'Dataset reporting coverage'
    assert events[0]['read_at'] is None
    assert events[0]['message'] == 'Reporting coverage B: Second.\nReporting coverage A: First.'
    unread = filtered_notifications(store, user, status='unread', kind='data_quality', notifications=audience)
    assert len(unread) == 1
    events = notification_events(store, user, unread, audience=audience)
    assert events[0]['title'] == 'Dataset reporting coverage' and 'First.' not in events[0]['message']


def test_hidden_notifications_never_expand_and_security_names_are_batched(setup, monkeypatch):
    store, admin = setup
    viewer_id = create_user(store, 'viewer', 'synthetic-viewer-password', actor=admin)
    viewer = {'id': viewer_id, 'role': 'viewer', 'active': 1}
    with store.connect() as db:
        db.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,?)', ('hidden', 'synthetic', 'A00-A09', 'failed', 'invalid-json', '2026-01-01'))
    store.notify('forecast', 'Admin only', 'Hidden.', 'Forecasting', role='admin', record_id='hidden')
    store.notify('forecast', 'Other user only', 'Hidden.', 'Forecasting', user_id=admin['id'], record_id='hidden')
    for _ in range(5):
        store.notify('security', 'Account updated', f'Account {viewer_id}', 'Security', user_id=viewer_id)
    store.notify('security', 'Account updated', 'Account 999999', 'Security', user_id=viewer_id)
    queries = trace_reads(store, monkeypatch)
    content = page_content(store, viewer, 'Notifications', None, None)
    assert len(queries) == 2  # audience and one username batch
    assert not any('FROM forecasts' in sql or 'FROM rankings' in sql for sql in queries)
    from plotly.utils import PlotlyJSONEncoder
    rendered = json.dumps(content, cls=PlotlyJSONEncoder)
    assert 'Hidden.' not in rendered and rendered.count('viewer') == 5
    assert 'Account permissions were updated.' in rendered


def test_empty_filtered_page_does_not_load_related_records(setup, monkeypatch):
    store, user = setup
    queries = trace_reads(store, monkeypatch)
    assert page_content(store, user, 'Notifications', None, None, notification_type='forecast')
    assert len(queries) == 1
