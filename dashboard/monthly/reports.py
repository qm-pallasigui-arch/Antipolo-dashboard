"""Inspectable, persisted reports for every historically reported block."""
import csv
import html
import io
import json
import secrets

from .domain import LIMITATIONS, annual_history, now
from .forecast import METHOD_PENDING
from .forecasting.config import RANKING_SCOPE
from .navigation import PUBLIC_NOTICE
from .components import display_value, readable_text
from .repositories.ranking_repository import RankingRepository
from .typography import FONT, report_font_faces
from .interpretation import forecast_explanation, group_summary, metric_interpretation


def build_report(store, user, code, audience='technical'):
    if not user or not user.get('active'):
        raise PermissionError('Authentication required.')
    if audience not in ('technical', 'nontechnical'):
        raise ValueError('Choose a technical or non-technical report.')
    dataset = store.active()
    if not dataset:
        raise ValueError('No active dataset.')
    block = next((b for b in dataset['blocks'] if b['icd10_block'] == code), None)
    if not block:
        raise ValueError('Select a historically reported ICD-10 block.')
    model_run = store.latest_model_run(dataset['dataset_signature'], code)
    forecast = model_run if model_run and model_run['forecast_status'] == 'hybrid_completed' else None
    report = dict(report_id=secrets.token_hex(16), generated_at=now(), dataset_signature=dataset['dataset_signature'],
                  schema_version=2, audience=audience,
                  provenance=dataset['provenance'], source_file=dataset['source_file'],
                  block={key: block[key] for key in ('icd10_block', 'icd10_description')},
                  annual_history=annual_history(dataset, code), historical_observations=[r for r in dataset['observations'] if r['icd10_block'] == code],
                  model_status=(model_run or {}).get('forecast_status', 'not_run'), latest_model_run=model_run,
                  forecast=forecast,
                  forecast_explanation=forecast_explanation(dataset, code, forecast) if forecast else (model_run or {}).get('error') or ('Model status: ' + model_run['forecast_status'] if model_run else METHOD_PENDING),
                  interpretation=LIMITATIONS, limitations=LIMITATIONS,
                  projected_ranking=RankingRepository(store).latest(dataset['dataset_signature']))
    report['disease_names'] = {b['icd10_block']: b['icd10_description'] for b in dataset['blocks']}
    report['all_groups'] = group_summary(store, dataset)
    report['metric_interpretation'] = metric_interpretation(model_run, report['historical_observations'])
    if audience == 'nontechnical':
        report.pop('latest_model_run')
        report.pop('metric_interpretation')
        if forecast:
            report['forecast'] = {key: forecast.get(key) for key in (
                'forecast_values', 'forecast_created_at', 'training_cutoff', 'projected_total',
                'model_label', 'methodology_status', 'is_prototype', 'forecast_status')}
    with store.connect() as db:
        db.execute('INSERT INTO reports VALUES (?,?,?,?,?,?)', (report['report_id'], dataset['dataset_signature'], code, user['id'], json.dumps(report), now()))
        store.audit(user['id'], 'report_generation', report['report_id'], db)
        store.notify('report', 'Report generated', code, 'Reports', user_id=user['id'], record_id=report['report_id'], db=db)
    return report


def export_csv(report):
    output = io.StringIO(newline='')
    columns = ['dataset_signature', 'icd10_block', 'month', 'consultation_count', 'observation_status', 'forecast_label', 'is_prototype', 'methodology_status', 'forecast_note', 'report_audience', 'schema_version']
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    for row in report['historical_observations']:
        writer.writerow({**{k: row[k] for k in columns if k in row and k != 'month'}, 'month': f'{row["year"]}-{row["month_number"]:02}',
                         'report_audience': report.get('audience', 'technical'), 'schema_version': report.get('schema_version', 1)})
    for row in (report.get('forecast') or {}).get('forecast_values', []):
        writer.writerow(dict(dataset_signature=report['dataset_signature'], icd10_block=report['block']['icd10_block'],
                             month=row['month'], consultation_count=row['consultation_count'], observation_status='forecast', forecast_label=report['forecast']['model_label'],
                             is_prototype=report['forecast']['is_prototype'], methodology_status=report['forecast']['methodology_status'], forecast_note=report['forecast_explanation'],
                             report_audience=report.get('audience', 'technical'), schema_version=report.get('schema_version', 1)))
    return output.getvalue()


def export_html(report):
    from .charts import trend_figure
    rows = report['historical_observations']
    forecast = report.get('forecast')
    figure = trend_figure({'observations': rows}, report['block']['icd10_block'], forecast)
    esc = lambda value: html.escape(str(value))
    ranking = report.get('projected_ranking') or {}
    months = ranking.get('forecast_months', [])
    period = ' to '.join([months[0], months[-1]]) if months else 'Unavailable'
    forecast_context = ''
    if forecast:
        values = forecast['forecast_values']
        forecast_context = ('<p>Forecast generated: ' + esc(forecast['forecast_created_at'])
                            + ' · Forecast period: ' + esc(values[0]['month'] + ' to ' + values[-1]['month'])
                            + ' · Last observed month: ' + esc(forecast.get('training_cutoff') or 'Unavailable') + '</p>')
    def ranking_rows(records):
        return [{'Rank': r['rank'], 'Disease group': r['icd10_block'] + ' · ' + report.get('disease_names', {}).get(r['icd10_block'], ''),
                 'Consultations · forecast period': round(r['projected_total'], 1)} for r in records]
    def table(records):
        if not records:
            return '<p>None recorded.</p>'
        keys = list(records[0])
        return '<table><thead><tr>' + ''.join('<th>' + esc(k) + '</th>' for k in keys) + '</tr></thead><tbody>' + ''.join(
            '<tr>' + ''.join('<td>' + ('Unknown / unavailable' if r.get(k) is None else esc(display_value(r.get(k), k))) + '</td>' for k in keys) + '</tr>' for r in records) + '</tbody></table>'
    technical = report.get('audience', 'technical') == 'technical'
    model_details = ('<h2>Model performance</h2>' + ''.join('<p>' + esc(text) + '</p>' for text in report.get('metric_interpretation', []))
                     + '<pre>' + esc(json.dumps(report.get('latest_model_run') or {'status': report['model_status']}, indent=2)) + '</pre>') if technical else ''
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Antipolo monthly consultation report</title>'
            '<style>' + report_font_faces() + 'body{font:14px ' + FONT + ';max-width:1100px;margin:40px auto;padding:20px;color:#16334a}table{border-collapse:collapse;width:100%;font-size:12px}td,th{border:1px solid #ddd;padding:6px;text-align:left}pre{white-space:pre-wrap;overflow-wrap:anywhere}@media print{body{margin:0}}</style>'
            '<h1>' + esc(report['block']['icd10_block'] + ' · ' + report['block']['icd10_description']) + '</h1>'
            '<p>' + ('Technical report' if technical else 'Non-technical report') + '</p>'
            '<p>As of ' + esc(report['generated_at']) + ' · Source: ' + esc(report['source_file']) + '</p>'
            '<details><summary>Dataset reference</summary>' + esc(report['dataset_signature']) + '</details>'
            '<h2>Source and provenance</h2><pre>' + esc(json.dumps(report['provenance'], indent=2, ensure_ascii=False)) + '</pre>'
            '<p>Source file: ' + esc(report['source_file']) + '</p>'
            '<h2>Annual Top-5 history</h2>' + table([{**r, 'top5_present': 'Unknown' if r['status'] == 'city_report_unavailable' else r['top5_present']} for r in report['annual_history']])
            + '<h2>Historical monthly trend</h2>' + figure.to_html(full_html=False, include_plotlyjs=True)
            + '<h2>' + esc(forecast['model_label'] if forecast else 'Forecast') + '</h2><p>' + esc(readable_text(report['forecast_explanation'])) + '</p>' + forecast_context + table(forecast['forecast_values'] if forecast else [])
            + model_details
            + '<h2>All seven disease groups</h2>' + table(report.get('all_groups', []))
            + '<p>Observed totals cover different reported months. Individual latest forecasts can belong to different batches; only the ranking below establishes a comparable ranking context.</p>'
            + '<h2>' + ('Projected Top Five' if (report.get('projected_ranking') or {}).get('top_five_status') == 'available' else 'Projected Top Five unavailable') + '</h2>'
            + '<p>' + esc(PUBLIC_NOTICE if (report.get('projected_ranking') or {}).get('is_prototype') else '') + '</p>'
            + '<p>Forecast period: ' + esc(period) + '</p><details><summary>Ranking reference</summary>' + esc(ranking.get('forecast_run_group_id', 'Unavailable')) + '</details>'
            + table(ranking_rows((report.get('projected_ranking') or {}).get('top_five', [])))
            + '<h3>Complete projected ranking</h3>' + table(ranking_rows((report.get('projected_ranking') or {}).get('rankings', [])))
            + '<p>' + esc(RANKING_SCOPE) + '</p>'
            + '<p>' + esc(' '.join((report.get('projected_ranking') or {}).get('warnings', []))) + '</p>'
            + '<h2>Interpretation and limitations</h2><p>' + esc(report['limitations']) + '</p>'
            + '<h2>Monthly observations and availability</h2>' + table([{k: r[k] for k in ('year', 'month', 'consultation_count', 'observation_status')} for r in rows]) + '</html>')
