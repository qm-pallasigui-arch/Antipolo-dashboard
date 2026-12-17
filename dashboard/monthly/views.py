"""Module views composed from the shared monthly component library."""
import json
from datetime import datetime
from urllib.parse import quote

from dash import dcc, html

from .charts import trend_figure, has_intervals, evaluation_figure
from .components import (badge, disclosure, empty_state, message, metric_card,
                         metric_grid, section, table, timestamp, format_number,
                         forecast_outcome, readable_text, ranked_list, chart_controls, disease_label)
from .domain import AVAILABLE_YEARS, PROVENANCE, annual_history
from .forecast import METHOD_PENDING
from .forecasting.config import RANKING_SCOPE
from .navigation import PUBLIC_NOTICE
from .repositories.ranking_repository import RankingRepository
from .interpretation import forecast_explanation, group_summary, metric_interpretation, metric_reference

DESCRIPTIONS = {
    'Dashboard': 'A clear view of monthly consultations, reporting coverage and model outcomes.',
    'Disease Trends': 'Explore all historically reported ICD-10 blocks and their data availability.',
    'Forecasting': 'View monthly consultation estimates for all seven ICD-10 blocks.',
    'Model Performance & Insights': 'Review hybrid model evaluation evidence and limitations.',
    'Data & Quality': 'Review source data, reporting coverage and data quality before activation.',
    'Reports': 'Export historical trends, forecast availability and supporting evidence.',
    'Notifications': 'Keep track of dataset updates, reports and system activity.',
    'Help & About': 'Understand the study, its data and how to use the application.',
}


def provenance(dataset=None):
    return section('Data provenance', [html.Dl([
        html.Div([html.Dt(k.replace('_', ' ').capitalize()), html.Dd(', '.join(map(str, v)) if isinstance(v, list) else v)])
        for k, v in (dataset or {}).get('provenance', PROVENANCE).items()]),
        disclosure('Source file and dataset signature', [html.P((dataset or {}).get('source_file', 'Not uploaded')),
            html.Code((dataset or {}).get('dataset_signature', 'No active dataset'))])])


def trend_chart(dataset, code, forecast=None, focus_forecast=False):
    return dcc.Graph(figure=trend_figure(dataset, code, forecast, focus_forecast), responsive=True, config={'displaylogo': False, 'responsive': True})


def block_summary(block, latest=None):
    cards = [metric_card('Annual Top-5 recurrence', f'{block["top5_year_count"]} / 8', 'Available reporting years'),
             metric_card('Reported monthly observations', str(block['reported_month_count']), 'Coverage count; reported zeros included'),
             metric_card('Data quality', 'Coverage assessed', coverage_text(block))]
    cards.append(metric_card('Latest observation', f'{latest["consultation_count"]:,}' if latest else 'Not available', f'{latest["month"]} {latest["year"]} consultations' if latest else 'No reported observation'))
    return metric_grid([cards[-1], *cards[:-1]])


def coverage_text(block):
    return block['coverage_summary']


def coverage_rows(dataset):
    represented = {row['icd10_block'] for row in dataset['observations']}
    return [{**block, 'upload_status': 'In upload' if block['icd10_block'] in represented else badge('Not in upload'),
             **({key: '—' for key in ('top5_year_count', 'reported_month_count', 'observed_zero_count')}
                if block['icd10_block'] not in represented else {})}
            for block in dataset['blocks']]


def quality(dataset):
    return disclosure(f'Data-quality warnings ({len(dataset["warnings"])})',
                      [html.Ul([html.Li(w) for w in dataset['warnings']])])


def dataset_review(dataset, status='Active'):
    rows = dataset['observations']
    counts = {s: sum(r['observation_status'] == s for r in rows) for s in
              ('observed', 'observed_zero', 'city_report_unavailable', 'outside_annual_top5')}
    issues = [dict(category='Reporting availability' if 'unavailable' in w.lower() else
                   'Reported zeros' if 'zeros' in w.lower() else 'Other warning', severity='Warning', detail=w)
              for w in dataset.get('warnings', [])]
    return section('Dataset review summary', [
        html.P('Upload status: ' + status + '. Dataset version: ' + dataset['dataset_signature'][:12]),
        metric_grid([metric_card(label, str(value)) for label, value in [
            ('Total normalized records', len(rows)), ('Reported monthly observations', counts['observed'] + counts['observed_zero']),
            ('Reported zeros', counts['observed_zero']), ('City report unavailable', counts['city_report_unavailable']),
            ('Outside annual Top Five', counts['outside_annual_top5']), ('Validation errors', 0), ('Warnings', len(issues))]]),
        html.P('Only uploads that pass validation reach this preview. Rejected uploads show the first blocking error above; validation stops there, so a full rejected-file error count is not available.', className='m-muted'),
        disclosure('Locate validation warnings', [table(issues, ['category', 'severity', 'detail'], filterable=True)]),
        disclosure('Filter source observations', [table(rows, ['icd10_block', 'year', 'month', 'consultation_count', 'observation_status'], filterable=True)])])


def all_groups(store, dataset):
    return section('All seven disease groups', [table(group_summary(store, dataset)),
        html.P('Observed totals cover each group\'s reported months, which differ. Forecast totals use each row\'s stated period and latest compatible attempt; this table is not a ranking. Use Projected Top Five for comparable batch rankings.', className='m-muted')], id='m-all-groups')


def coverage_panel(store, dataset):
    """Active coverage beside persistent upload controls; pending previews stay separate."""
    if not dataset:
        return section('Coverage and data quality', [empty_state('No active coverage to review',
            'Coverage will appear after an administrator activates a verified monthly dataset.')])
    return html.Div([dataset_review(dataset), section('Coverage and data quality', [table(coverage_rows(dataset),
        ['icd10_block', 'icd10_description', 'top5_year_count', 'reported_month_count', 'observed_zero_count', 'upload_status']),
        *[message(text, 'warning') for text in grouped_failures(store, dataset)], quality(dataset),
        disclosure('Missing periods by block', [table(dataset['blocks'], ['icd10_block', 'missing_years', 'missing_months'])])],
        'Active dataset coverage. All historically reported blocks remain available for descriptive analysis.')], className='m-panel-stack')


def data_status(dataset, user, forecast=None):
    observations = [r for r in (dataset or {}).get('observations', []) if r['consultation_count'] is not None]
    latest = max(observations, key=lambda r: (r['year'], r['month_number']), default=None)
    through = datetime(latest['year'], latest['month_number'], 1).strftime('%B %Y') if latest else 'No reported observations'
    return section('Data status · active dataset', [
        html.Dl([html.Div([html.Dt(label), html.Dd(value)]) for label, value in [
            ('Latest reported month · all groups', through),
            ('File uploaded', timestamp((dataset or {}).get('uploaded_at'))),
            ('Selected group · model attempt', forecast_outcome(forecast))]]),
        html.A('Review data quality', href='/?module=Data%20%26%20Quality')],
        'Antipolo City · ages 5–19. Upload time does not indicate the age of the observations.', id='m-data-status')


def no_data(page, user):
    action = html.A('Go to data upload', href='/?module=Data%20%26%20Quality', className='m-button m-button--primary') if user['role'] == 'admin' else None
    state = empty_state('No monthly dataset is active', 'Upload and activate a verified monthly dataset to view consultation trends.'
                        if user['role'] == 'admin' else 'An administrator needs to activate the monthly dataset before results can be viewed.', action)
    if page == 'Dashboard':
        return [html.Div([
            section('Projected Top Five', [state], variant='featured', className='m-panel m-span-8 m-ranking-card'),
            html.Div(data_status(None, user), className='m-span-4'),
            section('Selected group at a glance', [metric_grid([metric_card(label, 'Not available', detail) for label, detail in [
            ('Annual Top-5 recurrence', 'Available reporting years'), ('Reported monthly observations', 'Reported zeros are included'),
            ('Model status', 'No model run yet'), ('Latest observation', 'Monthly consultation count')]])], className='m-panel m-span-12 m-kpi-strip'),
            section('Monthly consultation trend', [empty_state('No observations available', 'Activate a dataset to view the monthly trend.')], className='m-panel m-span-12')], className='m-layout-grid')]
    return [section('Get started with monthly data', [state]), provenance()]


def page_content(store, user, page, dataset, code, horizon=12, notification_status='all', notification_type='all', history_window='recent', *, split_forecast=False):
    """Optionally separate values so persistent run controls can sit after the chart."""
    notice = [message(PUBLIC_NOTICE, 'warning')] if dataset and store.is_prototype and page in (
        'Dashboard', 'Forecasting', 'Model Performance & Insights', 'Reports') else []
    content = _page_content(store, user, page, dataset, code, horizon, notification_status, notification_type, history_window)
    values = []
    if split_forecast and page == 'Forecasting':
        values = [part for part in content if getattr(part, 'id', None) in ('m-forecast-estimates', 'm-all-groups')]
        content = [part for part in content if getattr(part, 'id', None) not in ('m-forecast-estimates', 'm-all-groups')]
    if page != 'Forecasting' or not dataset:
        content.append(html.Div(chart_controls(horizon, history_window, disabled=True), hidden=True))
    main = [html.Div(notice + content, **{'data-page': page})]
    return (main, values) if split_forecast else main


def _page_content(store, user, page, dataset, code, horizon=12, notification_status='all', notification_type='all', history_window='recent'):
    if page == 'Help & About':
        panels = [section('About this study', [html.P('Monthly infectious-disease consultation trends among individuals aged 5–19 in Antipolo City, Rizal.'),
            html.P('Each grouped ICD-10 block is one analytical unit. Its counts cannot be split into individual diseases.')]), section('How reporting and data quality work', [
                html.P('All seven historically represented ICD-10 blocks undergo data-quality assessment and Prophet + XGBoost modeling using available monthly observations. Explicit zeros are observations.'),
                html.P('Available years: ' + ', '.join(map(str, AVAILABLE_YEARS)) + '. City reports for 2020 and 2022 are unavailable and excluded from the denominator.'),
                html.P('Technical model outcomes are recorded for every candidate; coverage does not exclude a block from modeling.')]),
            section('Using the application', [html.Ol([html.Li('Start on Dashboard to review the latest observation and historical trend for your selected group. Check Data & Quality for reporting gaps.'),
                html.Li('Administrators: upload a monthly CSV or XLSX in Data & Quality, review the pending file, then Confirm & Activate.'),
                html.Li('Use the disease-group filter across pages. Overall rankings always cover all forecasted groups. Shaded chart bands identify months not reported.'),
                html.Li('Use Reports to download printable HTML, research data (JSON) or CSV values with availability labels.'),
                html.Li('Read Notifications for updates. Administrators manage authorized users through the Account menu.')])]),
            section('Glossary', [html.Dl([html.Div([html.Dt(term), html.Dd(text)]) for term, text in [
                ('ICD-10 block', 'A group of related diagnosis codes; the study analyzes each block as one unit.'),
                ('Observed zero', 'A report explicitly recorded zero consultations; this is different from missing data.'),
                ('MAE', 'Mean absolute error: the average size of prediction errors, in consultations.'),
                ('RMSE', 'Root mean squared error: an error measure in consultations that gives more weight to large misses.'),
                ('MASE', 'Mean absolute scaled error: error relative to a training-data reference; unavailable when that reference scale is undefined.')]])]),
            section('Forecasting methodology', [message('Final research results require approved methodology. Research forecasts remain provisional.', 'warning'),
                html.P('Prototype mode combines Prophet forecasts with XGBoost residual corrections over twelve future calendar months. Prototype outputs and evaluation are provisional; final thesis results remain blocked.'),
                disclosure('Research decisions awaiting approval', [html.Pre('Pending: chronological residual-training folds; features; tuning; evaluation metrics and splits; gap treatment; uncertainty intervals.')])])]
        return [html.Div([html.Div([panels[2], panels[0], panels[1], panels[4]], className='m-span-8 m-panel-stack'),
                              html.Div([panels[3], section('Source provenance', [
                                  html.A('View source provenance in Data & Quality', href='/?module=Data%20%26%20Quality')])],
                                  className='m-span-4 m-panel-stack')], className='m-layout-grid m-help-grid')]
    if page == 'Notifications':
        audience = store.notifications(user)
        notifications = filtered_notifications(store, user, notification_status, notification_type, notifications=audience)
        if not notifications:
            return [section('Activity', [empty_state('No matching notifications', 'Try another filter, or check back after new activity.')])]
        notifications = notification_events(store, user, notifications, audience=audience)
        groups = {}
        for item in notifications:
            groups.setdefault(timestamp(item['created_at']).split(',')[0], []).append(item)
        return [section(day, [html.Article([
            html.Div([html.H4(n['title']), *([badge('Needs review', 'warning')] if n.get('severity') in ('warning', 'error') or n['title'] == 'Password reset requested' else []),
                      *([html.Span('Unread', className='m-badge')] if not n['read_at'] else [])], className='m-activity-heading'),
            disclosure('View details', [html.P(n['message'])]) if len(n['message'] or '') > 200 else html.P(n['message']),
            html.Div([html.Small(timestamp(n['created_at'])), html.A('Open ' + n['related_module'],
                href='/account' if n['related_module'] == 'Security' else '/?module=' + quote(n['related_module']))], className='m-section-footer')
        ], className='m-activity-item') for n in items]) for day, items in groups.items()]
    if not dataset:
        return no_data(page, user)
    block = next((b for b in dataset['blocks'] if b['icd10_block'] == code), dataset['blocks'][0])
    code = block['icd10_block']
    model_run = store.latest_model_run(dataset['dataset_signature'], code) if page in ('Dashboard', 'Forecasting', 'Model Performance & Insights') else None
    forecast = model_run if model_run and model_run['forecast_status'] == 'hybrid_completed' else None
    summary = [html.P(coverage_text(block), className='m-muted')]
    outcome = message('Selected group · ' + code + ': ' + forecast_outcome(model_run), 'warning' if model_run and not forecast else 'info')
    if page == 'Dashboard':
        latest = next((r for r in reversed(dataset['observations']) if r['icd10_block'] == code and r['consultation_count'] is not None), None)
        estimates = [html.P(f'Showing 3 of {len(forecast["forecast_values"])} months; {max(0, len(forecast["forecast_values"]) - 3)} more are available in Forecasting.'),
            table(forecast['forecast_values'][:3], ['month', 'consultation_count']),
            html.A('View all forecast months', href='/?module=Forecasting'), *forecast_warnings(forecast)] if forecast else [
                empty_state('No completed forecast for the latest model run', 'Open Forecasting to review the latest attempt and available actions.')]
        return [html.Div([
            section('Selected group at a glance', [block_summary(block, latest)], className='m-panel m-span-12 m-kpi-strip'),
            section('Monthly consultation trend', [trend_chart(dataset, code),
                disclosure('View observed values', [table([r for r in dataset['observations'] if r['icd10_block'] == code], ['year', 'month', 'consultation_count', 'observation_status'])])],
                'Selected group · ' + code + '. Observed consultations; reporting gaps remain unknown.', className='m-panel m-span-12', id='m-overview-trend'),
            html.Div(data_status(dataset, user, model_run), className='m-span-4'),
            all_groups(store, dataset),
            html.Div(ranking_view(store, dataset), className='m-span-8'),
            section('Monthly consultation estimates', estimates, className='m-panel m-span-8'),
            section('Data-quality warnings', [quality(dataset), html.P('Available reporting years: ' + ', '.join(map(str, AVAILABLE_YEARS)))], className='m-panel m-span-4')], className='m-layout-grid')]
    if page == 'Disease Trends':
        return [html.Div([section('Monthly consultation trend', [trend_chart(dataset, code),
            html.P('Grey: city reports unavailable. Amber: this group was outside the annual Top Five. Both mean unknown counts. An open diamond marks an explicitly reported zero.', className='m-muted')],
            className='m-panel m-span-12', id='m-trends-chart'),
            section('Annual Top-5 history', [table([
                {**row, 'top5_present': 'Unknown' if row['status'] == 'city_report_unavailable' else row['top5_present']}
                for row in annual_history(dataset, code)])], className='m-panel m-span-5', id='m-annual-history'),
            section('Monthly records', [table(sorted([r for r in dataset['observations'] if r['icd10_block'] == code],
                key=lambda r: (r['year'], r['month_number']), reverse=True),
                ['year', 'month', 'consultation_count', 'observation_status'])],
                'Most recent months first. Sort a column to explore earlier records. Unavailable counts remain unknown.',
                className='m-panel m-span-7', id='m-monthly-records'), all_groups(store, dataset)], className='m-layout-grid')]
    if page == 'Data & Quality':
        return [disclosure('Source provenance and file details', [provenance(dataset)])]
    if page == 'Forecasting':
        if not forecast:
            return [section('Forecast availability', [*summary, outcome,
                empty_state('No completed forecast for the latest model run',
                'An administrator can generate research estimates for the active dataset.')],
                right=chart_controls(horizon, history_window, disabled=True)), all_groups(store, dataset)]
        horizon = horizon if horizon in (3, 6, 12) else 12
        shown = {**forecast, 'forecast_values': forecast['forecast_values'][:horizon],
                 'baseline_forecast': forecast.get('baseline_forecast', [])[:horizon]}
        values = shown['forecast_values']
        return [section('Saved forecast · active dataset', [
            html.P(f'Forecast period: {forecast["forecast_values"][0]["month"]} to {forecast["forecast_values"][-1]["month"]} · showing {horizon} months'),
            trend_chart(dataset, code, shown, focus_forecast=history_window != 'full'),
            html.Div([html.H4('What this graph shows'),
                *[html.P(part) for part in forecast_explanation(dataset, code, forecast, horizon=horizon).split('\n\n')]],
                id='m-forecast-explanation', className='m-forecast-reading'),
            html.P('Prediction intervals are not available for this model run. The line shows point estimates only.', className='m-muted')
                if not has_intervals(values) else html.P('The shaded band shows the prediction interval supplied with this run.'),
            chart_controls(horizon, history_window),
            html.P('Selected group · ' + code + ' · Last observed month: ' + str(forecast.get('training_cutoff') or 'Unavailable')
                   + ' · Generated: ' + timestamp(forecast['forecast_created_at']), className='m-muted'),
            *forecast_warnings(forecast)], className='m-panel m-span-8', id='m-saved-forecast'),
            section(f'Estimated consultations · first {horizon} forecast months', [table(values, ['month', 'consultation_count']),
                disclosure('Source and calculation details', [html.P('Last observed month: ' + forecast['training_cutoff']),
                    html.P('Forecast run: ' + forecast['forecast_run_id']), html.Code(forecast['dataset_signature'])])],
                className='m-panel m-span-4', id='m-forecast-estimates'), all_groups(store, dataset)]
    if page == 'Model Performance & Insights':
        details = ({k: forecast.get(k) for k in ('forecast_run_id', 'model_label', 'n_observations',
                    'horizon_months', 'model_metadata', 'evaluation', 'warnings')} if forecast else {'status': 'not_available'})
        if user['role'] != 'admin':
            details.pop('model_metadata', None)
        return [outcome, *performance_comparison(model_run, [r for r in dataset['observations'] if r['icd10_block'] == code]), section('Research details', [
            *forecast_warnings(forecast),
            disclosure('Chronological evaluation and run details', [html.Pre(json.dumps(details, indent=2))]),
            *([] if forecast else [message(readable_text(METHOD_PENDING), 'warning')])])]
    reported = [r for r in dataset['observations'] if r['consultation_count'] is not None]
    latest_reported = max(reported, key=lambda r: (r['year'], r['month_number']), default=None)
    through = datetime(latest_reported['year'], latest_reported['month_number'], 1).strftime('%B %Y') if latest_reported else 'Unavailable'
    return [section('Report scope', [html.P('Latest reported month in active dataset: ' + through), html.P('Selected group: ' + code + ' · ' + disease_label(block['icd10_description'])),
        html.P('HTML and JSON include this group’s history, latest model attempt and evaluation, plus overall rankings across all compatible forecasted groups. CSV contains only the selected group’s historical and available forecast values.'),
        html.P('Exports use the active dataset and saved results; the chart window does not limit exported months.')])]


def forecast_warnings(forecast):
    if not forecast:
        return []
    return [disclosure('Research methods and limitations',
        [html.Ul([html.Li(w) for w in forecast.get('warnings', [])])])]


def ranking_view(store, dataset):
    ranking = RankingRepository(store).latest(dataset['dataset_signature'])
    title = 'Projected Top Five' if ranking and ranking.get('top_five_status') == 'available' else 'Projected ranking'
    months = ranking.get('forecast_months', []) if ranking else []
    period = 'Forecast period unavailable'
    if months:
        start, end = (datetime.fromisoformat(month[:7] + '-01') for month in (months[0], months[-1]))
        years = str(start.year) if start.year == end.year else f'{start.year}–{end.year}'
        title += ' · ' + years
        period = (start.strftime('%b') if start.year == end.year else start.strftime('%b %Y')) + ' to ' + end.strftime('%b %Y')
    header = title
    props = dict(className='m-panel m-ranking-card', variant='featured', right=badge('Provisional', 'warning') if store.is_prototype else None)
    subtitle = 'All disease groups · Overall ranking; independent of the selected disease group.'
    if ranking:
        subtitle += f' Last generated: {timestamp(ranking["generated_at"])}'
    if not ranking:
        return section(header, [empty_state('No projected ranking yet',
            'Generate forecasts to compare the disease groups over twelve months after the dataset endpoint.')], subtitle, **props)
    names = {b['icd10_block']: b['icd10_description'] for b in dataset['blocks']}
    rows = ranking['top_five'] or ranking['rankings']
    count = len(ranking['rankings'])
    return section(header, [
        html.P('Estimated consultations, ' + period, className='m-ranking-units'),
        *([] if ranking['top_five'] else [message(
            f'Incomplete ranking: {count} valid forecasts; at least five are needed for a Projected Top Five.', 'warning'),
            html.P('Review the failed groups in Forecasting before generating again.')]),
        ranked_list(rows, names) if rows else empty_state('No valid projected totals', 'Review the failed groups in Forecasting before generating again.'),
        *[message(w, 'warning') for w in ranking['warnings'] if not w.startswith('Projected Top Five unavailable:')
          and (ranking['top_five'] or w != 'Some block forecasts failed; this ranking is incomplete.')],
        *([disclosure(f'All projected totals ({count} groups)', [ranked_list(ranking['rankings'], names)])] if ranking['top_five'] else []),
        html.P(RANKING_SCOPE, className='m-muted'),
        disclosure(f'Calculation details ({count} groups)', [html.P('Ranking batch: ' + ranking['forecast_run_group_id']),
            table(ranking['rankings'], ['icd10_block', 'forecast_run_id']), html.P(ranking['tie_rule']),
            html.P('Displayed totals are rounded; rankings use unrounded values.')])], subtitle, **props)


def performance_comparison(forecast, observations=()):
    evaluation = (forecast or {}).get('evaluation', {})
    if evaluation.get('status') != 'completed':
        return [section('Evaluation summary', [empty_state('No evaluation available',
            evaluation.get('reason', 'Generate a completed forecast before reviewing evaluation results.'))]),
            section('How to interpret these metrics', [html.P(text) for text in metric_interpretation(forecast, observations)])]
    figure = evaluation_figure(evaluation)
    scores = evaluation['hybrid']
    improvement = evaluation['mae_improvement']
    result = 'Residual correction reduced average absolute error.' if improvement > 0 else 'Residual correction increased average absolute error.' if improvement < 0 else 'Residual correction left average absolute error unchanged.'
    months = evaluation['test_months']
    rounded_equal = format_number(evaluation['prophet'].get('mae'), 'mae') == format_number(scores.get('mae'), 'mae')
    return [section('Evaluation summary', [
            html.P(f'Evaluation period: {months[0]} to {months[-1]} · {len(months)} evaluated observations.' if months else 'Evaluation period unavailable.'),
            message(result + f' MAE improvement from correction: {format_number(improvement, "mae_improvement")} consultations.'),
            *([html.P('The displayed MAE values round to the same number. The difference uses unrounded values and does not establish practical benefit.', className='m-muted')] if rounded_equal and improvement != 0 else []),
            metric_grid([metric_card(label, format_number(scores.get(key), key),
                [detail, html.Br(), html.Strong('Reference values: '), metric_reference(forecast, key)]) for label, key, detail in [
                ('Mean absolute error (MAE)', 'mae', 'Average absolute error in consultations; lower is better.'),
                ('Root mean squared error (RMSE)', 'rmse', 'Error in consultations, with greater weight on large misses.'),
                ('Mean absolute scaled error (MASE)', 'mase', 'Error relative to a training-data reference scale.')]]),
            *([html.P('MASE is unavailable because the training-data reference scale is undefined.', className='m-muted')] if scores.get('mase') is None else [])],
            className='m-panel m-kpi-strip m-performance-summary'),
            html.Div([section('Observed consultations and held-out predictions', [dcc.Graph(figure=figure, responsive=True, config={'displaylogo': False})],
                className='m-panel m-span-8', id='m-performance-chart'),
            section('Model comparison', [table([dict(model='Prophet baseline', **evaluation['prophet']), dict(model='Hybrid research forecast', **scores),
                dict(model='Hybrid minus Prophet (negative means lower error)', **{key: scores[key] - evaluation['prophet'][key]
                     if scores.get(key) is not None and evaluation['prophet'].get(key) is not None else None for key in ('mae', 'rmse', 'mase')})]),
            disclosure('View comparison values', [table([
                dict(month=month, observed=actual, prophet_baseline=base, hybrid_forecast=hybrid)
                for month, actual, base, hybrid in zip(evaluation['test_months'], evaluation['actual'],
                                                      evaluation['prophet_predictions'], evaluation['hybrid_predictions'])])])],
                className='m-panel m-span-4', id='m-performance-comparison')], className='m-layout-grid m-performance-grid'),
            section('How to interpret these metrics', [html.P(text) for text in metric_interpretation(forecast, observations)], id='m-metric-interpretation')]


def filtered_notifications(store, user, status='all', kind='all', *, notifications=None):
    notifications = store.notifications(user) if notifications is None else notifications
    return [n for n in notifications
            if (status == 'all' or status == 'unread' and not n['read_at'] or status == 'read' and n['read_at'])
            and (kind == 'all' or n['type'] == kind)]


def notification_events(store, user, visible, *, audience=None):
    """Group only explicit run links or coverage emitted after an activation."""
    coverage = {}
    activation = None
    audience = store.notifications(user) if audience is None else audience
    for item in reversed(audience):
        if item['type'] == 'dataset' and item['title'] == 'Dataset activated':
            activation = item['id']
        if item['type'] == 'data_quality' and 'Reporting coverage' in item['title'] and activation:
            coverage[item['id']] = ('coverage', activation)
    events = {}
    results, usernames = store.notification_context(visible)
    for item in visible:
        key = coverage.get(item['id'], ('single', item['id']))
        text = notification_text(item, usernames)
        title = item['title']
        ranking = False
        if key[0] == 'coverage':
            title = 'Dataset reporting coverage'
            text = item['title'] + ': ' + text
        if item['type'] == 'forecast' and item.get('related_record_id'):
            ref = item['related_record_id']
            result, ranking = results.get(ref, ({}, False))
            # Legacy results have no explicit batch identity. Keep their
            # original notices separate instead of guessing a shared run.
            if result.get('forecast_run_group_id'):
                key = ('forecast', result['forecast_run_group_id'])
                title = 'Forecast run'
                if ranking:
                    title += f': {len(result["rankings"])} completed, {len(result.get("failed_blocks", []))} failed'
                    text = 'Completed blocks: ' + ', '.join(r['icd10_block'] for r in result['rankings']) + '. Failed blocks: ' + (', '.join(result.get('failed_blocks', [])) or 'None') + '.'
                else:
                    text = result['icd10_block'] + ': ' + forecast_outcome(result)
        if key not in events:
            events[key] = {**item, 'title': title, 'message': text}
        else:
            event = events[key]
            # Timestamp ties can place a block notice before the final summary.
            # Prefer the saved ranking outcome regardless of arrival order.
            if ranking:
                event['title'] = title
            severity_order = {'info': 0, 'success': 0, 'warning': 1, 'error': 2}
            if severity_order.get(item.get('severity'), 0) > severity_order.get(event.get('severity'), 0):
                event['severity'] = item['severity']
            event['message'] += '\n' + text
            event['read_at'] = event['read_at'] if item['read_at'] else None
    return list(events.values())


def notification_text(item, usernames):
    text = item['message'] or ''
    if item['type'] == 'security' and item['title'] == 'Authorized account created' and ' ' not in text:
        return f'Account “{text}” was created.'
    if item['type'] == 'security' and text.startswith('Account ') and text[8:].isdigit():
        username = usernames.get(int(text[8:]))
        return f'Permissions for account “{username}” were updated.' if username is not None else 'Account permissions were updated.'
    if item['type'] == 'forecast':
        for status in ('xgboost_insufficient_history', 'xgboost_failed', 'prophet_failed', 'forecast_failed'):
            text = text.removeprefix(status + ': ')
    return readable_text(text)


def grouped_failures(store, dataset, batch=None):
    """Group identical saved causes without inferring a cause from coverage."""
    groups = {}
    runs = store.latest_model_runs(dataset['dataset_signature'], [block['icd10_block'] for block in dataset['blocks']])
    for block in dataset['blocks']:
        code = block['icd10_block']
        run = runs.get(code)
        if not run or run.get('forecast_status') in ('running', 'hybrid_completed'):
            continue
        if batch and run.get('forecast_run_group_id') != batch['id']:
            continue
        groups.setdefault(forecast_outcome(run), []).append(code)
    return [', '.join(codes) + ': ' + cause for cause, codes in groups.items()]
