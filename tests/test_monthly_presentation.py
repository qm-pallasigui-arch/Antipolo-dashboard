"""Presentation contracts that protect interpretation and authorization."""
import json

import pytest

from dashboard.monthly.charts import trend_figure
from dashboard.monthly.components import format_number
from dashboard.monthly.store import Store
from dashboard.monthly.security import create_user
from dashboard.monthly.views import notification_events, page_content


def test_intervals_are_never_invented():
    values = [{'month': '2026-01', 'consultation_count': 10}]
    figure = trend_figure({'observations': []}, 'A00-A09', {'forecast_values': values})
    assert not any(trace.fill == 'tonexty' for trace in figure.data)
    values[0].update(lower=7, upper=14)
    figure = trend_figure({'observations': []}, 'A00-A09', {'forecast_values': values})
    assert any(trace.fill == 'tonexty' for trace in figure.data)
    values[0]['lower'] = 12
    figure = trend_figure({'observations': []}, 'A00-A09', {'forecast_values': values})
    assert not any(trace.fill == 'tonexty' for trace in figure.data)


def test_read_selection_cannot_mark_hidden_notifications(tmp_path):
    store = Store(tmp_path / 'state.sqlite3')
    uid = create_user(store, 'researcher', 'long-test-password', bootstrap=True)
    viewer_id = create_user(store, 'viewer', 'long-viewer-password', actor={'id': uid, 'role': 'admin', 'active': 1})
    viewer = {'id': viewer_id, 'role': 'viewer', 'active': 1}
    store.notify('report', 'Report ready', 'Your report is ready.', 'Reports', user_id=viewer_id)
    store.notify('data', 'Dataset updated', 'The dataset changed.', 'Data & Quality')
    visible = store.notifications(viewer)
    store.mark_read(viewer, [visible[0]['id'], 1])
    assert sum(bool(n['read_at']) for n in store.notifications(viewer)) == 1
    with store.connect() as db:
        assert db.execute('SELECT count(*) FROM notification_reads WHERE notification_id=1 AND user_id=?', (viewer_id,)).fetchone()[0] == 0


def test_counts_are_readable_without_rounding_small_errors_to_zero():
    assert format_number(662.9724112233368, 'projected_total') == '663'
    assert format_number(.0001, 'mae') == '<0.001'
    assert format_number(None) == 'Unavailable'


@pytest.mark.parametrize('table_name', ['forecasts', 'rankings'])
@pytest.mark.parametrize('group_fields', [{}, {'forecast_run_group_id': None}, {'forecast_run_group_id': ''}])
def test_legacy_result_notifications_remain_separate_and_render(tmp_path, table_name, group_fields):
    store = Store(tmp_path / 'state.sqlite3')
    uid = create_user(store, 'researcher', 'long-test-password', bootstrap=True)
    user = {'id': uid, 'role': 'admin', 'active': 1}
    payload = json.dumps(group_fields)
    with store.connect() as db:
        if table_name == 'forecasts':
            db.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,?)',
                       ('legacy-result', 'synthetic', 'A00-A09', 'hybrid_completed', payload, '2026-01-01'))
        else:
            db.execute('INSERT INTO rankings VALUES (?,?,?,?)',
                       ('legacy-result', 'synthetic', payload, '2026-01-01'))
    for title in ('Legacy result one', 'Legacy result two'):
        store.notify('forecast', title, 'Original saved notice.', 'Forecasting', record_id='legacy-result')
    visible = [item for item in store.notifications(user) if item['type'] == 'forecast']
    events = notification_events(store, user, visible)
    assert len(events) == 2
    assert {event['title'] for event in events} == {'Legacy result one', 'Legacy result two'}
    assert all(event['message'] == 'Original saved notice.' for event in events)
    assert page_content(store, user, 'Notifications', None, None)
    with store.connect() as db:
        assert db.execute(f'SELECT payload FROM {table_name} WHERE id=?', ('legacy-result',)).fetchone()[0] == payload


def test_explicit_forecast_group_still_combines_notifications(tmp_path):
    store = Store(tmp_path / 'state.sqlite3')
    uid = create_user(store, 'researcher', 'long-test-password', bootstrap=True)
    user = {'id': uid, 'role': 'admin', 'active': 1}
    with store.connect() as db:
        for block in ('A00-A09', 'A15-A19'):
            payload = {'forecast_run_group_id': 'explicit-group', 'icd10_block': block,
                       'forecast_status': 'hybrid_completed'}
            db.execute('INSERT INTO forecasts VALUES (?,?,?,?,?,?)',
                       (block, 'synthetic', block, 'hybrid_completed', json.dumps(payload), '2026-01-01'))
    for block in ('A00-A09', 'A15-A19'):
        store.notify('forecast', 'Forecast saved', 'Original saved notice.', 'Forecasting', record_id=block)
    visible = [item for item in store.notifications(user) if item['type'] == 'forecast']
    events = notification_events(store, user, visible)
    assert len(events) == 1 and events[0]['title'] == 'Forecast run'
    assert 'A00-A09' in events[0]['message'] and 'A15-A19' in events[0]['message']
