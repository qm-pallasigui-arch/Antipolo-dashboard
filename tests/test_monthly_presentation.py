"""Presentation contracts that protect interpretation and authorization."""
import json

import pytest

from dashboard.monthly.charts import trend_figure
from dashboard.monthly.components import format_number
from dashboard.monthly.store import Store
from dashboard.monthly.security import create_user
from dashboard.monthly.views import notification_events, page_content


def test_data_currency_uses_last_reported_month_including_zero():
    from plotly.utils import PlotlyJSONEncoder
    from dashboard.monthly.views import data_status
    dataset = {'uploaded_at': '2026-12-10T01:00:00+00:00', 'observations': [
        {'year': 2025, 'month_number': 12, 'consultation_count': None},
        {'year': 2023, 'month_number': 1, 'consultation_count': 0},
        {'year': 2022, 'month_number': 12, 'consultation_count': 8},
    ]}
    content = json.dumps(data_status(dataset, {'role': 'viewer'}), cls=PlotlyJSONEncoder)
    assert 'January 2023' in content
    assert 'December 2025' not in content
    assert 'File uploaded' in content and '10 Dec 2026' in content
    assert 'Selected group' in content and 'all groups' in content


def test_equal_rounded_scores_do_not_imply_practical_improvement():
    from plotly.utils import PlotlyJSONEncoder
    from dashboard.monthly.views import performance_comparison
    evaluation = {'status': 'completed', 'test_months': ['2025-01', '2025-02'],
                  'actual': [0, 4], 'prophet_predictions': [0.0044, 4.0044],
                  'hybrid_predictions': [0.0043, 4.0043], 'mae_improvement': 0.0001,
                  'prophet': {'mae': 0.0044, 'rmse': 0.0044, 'mase': None},
                  'hybrid': {'mae': 0.0043, 'rmse': 0.0043, 'mase': None}}
    content = json.dumps(performance_comparison({'evaluation': evaluation}), cls=PlotlyJSONEncoder)
    assert '2 evaluated observations' in content
    assert 'round to the same number' in content
    assert 'does not establish practical benefit' in content


@pytest.mark.parametrize('summary_first', [True, False])
def test_grouped_notification_keeps_final_outcome_and_warning(summary_first):
    from types import SimpleNamespace
    results = {
        'block': ({'forecast_run_group_id': 'batch', 'icd10_block': 'A00-A09',
                   'forecast_status': 'forecast_failed'}, False),
        'ranking': ({'forecast_run_group_id': 'batch', 'rankings': [],
                     'failed_blocks': ['A00-A09']}, True),
    }
    notices = [dict(id=1, type='forecast', title='Block failed', message='Failure',
                    related_record_id='block', severity='warning', read_at=None),
               dict(id=2, type='forecast', title='Ranking saved', message='Summary',
                    related_record_id='ranking', severity='info', read_at='2026-12-10')]
    if summary_first:
        notices.reverse()
    store = SimpleNamespace(notification_context=lambda visible: (results, {}))
    events = notification_events(store, {}, notices, audience=notices)
    assert len(events) == 1
    assert events[0]['title'] == 'Forecast run: 0 completed, 1 failed'
    assert events[0]['severity'] == 'warning'
    assert events[0]['read_at'] is None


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
