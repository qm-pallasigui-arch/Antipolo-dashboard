"""Evidence contracts for post-grading presentation, not model accuracy claims."""
import copy
import csv
import io
import json
from types import SimpleNamespace

import pytest
from plotly.utils import PlotlyJSONEncoder

from dashboard.monthly.charts import calendar_line, evaluation_figure, trend_figure
from dashboard.monthly.interpretation import forecast_explanation, group_summary, metric_interpretation, metric_reference
from dashboard.monthly.reports import build_report, export_csv, export_html
from dashboard.monthly.views import dataset_review
from tests import test_monthly_system as acceptance

activate = acceptance.activate


@pytest.fixture
def store(tmp_path):
    return acceptance.store.__wrapped__(tmp_path)


@pytest.fixture
def users(store):
    return acceptance.users.__wrapped__(store)


def explanation_fixture(counts):
    dataset = {'blocks': [{'icd10_block': 'A00-A09', 'icd10_description': 'Intestinal infections'}],
               'observations': [dict(year=2025, month_number=m, consultation_count=0, icd10_block='A00-A09') for m in range(1, 13)]}
    run = {'forecast_status': 'hybrid_completed', 'methodology_status': 'provisional',
           'forecast_values': [dict(month=f'2026-{m:02}', consultation_count=v) for m, v in enumerate(counts, 1)]}
    return dataset, run


@pytest.mark.parametrize('counts,phrase', [
    (list(range(12)), 'rises or stays level'), (list(range(12, 0, -1)), 'falls or stays level'),
    ([0] * 12, 'stays constant'), ([0, 2] * 6, 'fluctuates')])
def test_explanation_direction_zero_reference_and_immutable_input(counts, phrase):
    dataset, run = explanation_fixture(counts)
    before = copy.deepcopy((dataset, run))
    text = forecast_explanation(dataset, 'A00-A09', run)
    assert phrase in text and 'recorded 0 consultations' in text
    assert '2026-01 to 2026-12' in text and 'provisional' in text
    assert f'{sum(counts):,.1f} estimated consultations' in text
    assert 'not an outbreak prediction' in text
    assert (dataset, run) == before


def test_explanation_does_not_compare_incomplete_history_or_old_success():
    dataset, run = explanation_fixture([3] * 12)
    dataset['observations'][0]['consultation_count'] = None
    assert 'comparison is unavailable' in forecast_explanation(dataset, 'A00-A09', run)
    run['forecast_status'] = 'forecast_failed'
    assert 'No completed forecast' in forecast_explanation(dataset, 'A00-A09', run)


def test_explanation_matches_selected_window_and_keeps_full_year_total():
    dataset, run = explanation_fixture([1, 2, 3, 200, 5, 6, 7, 8, 9, 10, 11, 12])
    text = forecast_explanation(dataset, 'A00-A09', run, horizon=3)
    assert '2026-01 to 2026-03 (3 months shown)' in text
    assert '6.0 estimated consultations' in text
    assert 'highest is 3.0' in text and 'highest is 200' not in text
    assert 'full twelve-month forecast totals 274.0' in text
    assert 'same 3 calendar months one year earlier' in text


@pytest.mark.parametrize('month,count,status,joined', [
    (12, 0, 'observed_zero', True), (12, 9, 'observed', True),
    (12, None, 'city_report_unavailable', False),
    (12, None, 'outside_annual_top5', False), (11, 9, 'observed', False)])
def test_forecast_transition_only_joins_adjacent_known_observations(month, count, status, joined):
    dataset = {'observations': [dict(year=2025, month_number=month, consultation_count=count,
                                   observation_status=status, icd10_block='A00-A09')]}
    forecast = {'forecast_values': [dict(month='2026-01', consultation_count=4)]}
    before = copy.deepcopy((dataset, forecast))
    figure = trend_figure(dataset, 'A00-A09', forecast)
    joins = [trace for trace in figure.data if trace.name == 'Observed-to-forecast transition']
    assert bool(joins) is joined
    if joined:
        assert list(joins[0].x) == ['2025-12-01', '2026-01-01']
        assert list(joins[0].y) == [count, 4]
        assert joins[0].showlegend is False and joins[0].hoverinfo == 'skip'
    assert (dataset, forecast) == before


def test_calendar_lines_keep_zero_connect_adjacent_and_break_omitted_months():
    dates, counts = calendar_line(['2025-04', '2025-01', '2025-02'], [2, 0, 3])
    assert dates == ['2025-01-01', '2025-02-01', '2025-03-01', '2025-04-01']
    assert counts == [0, 3, None, 2]
    figure = evaluation_figure(dict(test_months=['2025-01', '2025-03'], actual=[0, 2],
        prophet_predictions=[1, 2], hybrid_predictions=[0, 2]))
    assert all(trace.y[1] is None and trace.connectgaps is False for trace in figure.data)
    assert len({trace.marker.symbol for trace in figure.data}) == 3


def test_all_seven_summary_retains_absent_and_failed_groups():
    dataset, run = explanation_fixture([3] * 12)
    dataset['dataset_signature'] = 'synthetic'
    saved = {'A00-A09': run, 'A15-A19': dict(forecast_status='prophet_failed', forecast_values=run['forecast_values'])}
    rows = group_summary(SimpleNamespace(latest_model_runs=lambda *args: saved), dataset)
    assert len(rows) == 7 and rows[0]['projected_total'] == 36
    assert rows[1]['projected_total'] is None and rows[1]['status'] == 'prophet_failed'
    assert rows[2]['status'] == 'not_run' and rows[2]['observed_total'] is None


@pytest.mark.parametrize('scale,valid', [(2, True), (0, False), (None, False), (float('nan'), False)])
def test_metric_reference_requires_positive_finite_scale(scale, valid):
    run = dict(configuration={'mase_season_months': 12}, methodology_status='provisional',
        evaluation=dict(status='completed', actual=[0, 10], test_months=['2025-01', '2025-02'],
                        mase_scale=scale, train_end='2024-12-01'))
    text = ' '.join(metric_interpretation(run))
    assert ('MASE below 1' in text) is valid
    assert 'universal good/poor cutoff' in text and 'average 5.0' in text
    if valid:
        assert 'not a direct held-out naive-model comparison' in text
    assert ('Below 1' in metric_reference(run, 'mase')) is valid


def test_metric_reference_uses_saved_baseline_including_zero_without_grading():
    run = dict(evaluation=dict(status='completed', prophet=dict(mae=0, rmse=2.5)))
    assert 'Prophet MAE = 0' in metric_reference(run, 'mae')
    assert 'Prophet RMSE = 2.50' in metric_reference(run, 'rmse')
    assert 'No approved good/acceptable/poor cutoffs' in metric_reference(run, 'mae')
    run['evaluation']['status'] = 'unavailable'
    assert 'Unavailable' in metric_reference(run, 'mae')


def test_quality_summary_has_zero_and_unknown_counts_without_mutating_dataset(store, users):
    dataset = activate(store, users[0])
    before = copy.deepcopy(dataset)
    content = json.dumps(dataset_review(dataset), cls=PlotlyJSONEncoder)
    assert 'Reported zeros' in content and 'Validation errors' in content
    assert '"filter_action": "native"' in content and 'Locate validation warnings' in content
    assert 'first blocking error' in content and dataset == before


@pytest.mark.parametrize('audience', ['technical', 'nontechnical'])
def test_report_audiences_remove_quality_keep_provenance_and_csv_unknowns(store, users, audience):
    activate(store, users[0])
    report = build_report(store, users[1], 'A15-A19', audience)
    markup = export_html(report)
    assert report['schema_version'] == 2 and report['audience'] == audience
    assert '<h2>Data quality</h2>' not in markup and 'Coverage and data quality' not in markup
    assert 'warnings' not in report and 'source_annotations' not in report
    assert 'Source and provenance' in markup and 'Interpretation and limitations' in markup
    assert ('Model performance' in markup) is (audience == 'technical')
    assert ('latest_model_run' in report) is (audience == 'technical')
    rows = list(csv.DictReader(io.StringIO(export_csv(report))))
    assert all(r['report_audience'] == audience and r['schema_version'] == '2' for r in rows)
    assert any(r['consultation_count'] == '' and r['observation_status'] == 'city_report_unavailable' for r in rows)
    assert any(r['consultation_count'] == '0' and r['observation_status'] == 'observed_zero' for r in rows)
    assert len(report['all_groups']) == 7


def test_report_audience_is_validated_on_server(store, users):
    activate(store, users[0])
    with pytest.raises(ValueError, match='technical'):
        build_report(store, users[1], 'A00-A09', 'invalid')
