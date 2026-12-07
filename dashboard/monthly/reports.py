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


def build_report(store, user, code):
    if not user or not user.get('active'):
        raise PermissionError('Authentication required.')
    dataset = store.active()
    if not dataset:
        raise ValueError('No active dataset.')
    block = next((b for b in dataset['blocks'] if b['icd10_block'] == code), None)
    if not block:
        raise ValueError('Select a historically reported ICD-10 block.')
    model_run = store.latest_model_run(dataset['dataset_signature'], code)
    forecast = model_run if model_run and model_run['forecast_status'] == 'hybrid_completed' else None
    report = dict(report_id=secrets.token_hex(16), generated_at=now(), dataset_signature=dataset['dataset_signature'],
                  provenance=dataset['provenance'], source_file=dataset['source_file'], block=block,
                  annual_history=annual_history(dataset, code), historical_observations=[r for r in dataset['observations'] if r['icd10_block'] == code],
                  model_status=(model_run or {}).get('forecast_status', 'not_run'), latest_model_run=model_run,
                  warnings=dataset['warnings'], source_annotations=store.notes(dataset['dataset_signature']), forecast=forecast,
                  forecast_explanation=(PUBLIC_NOTICE if forecast.get('is_prototype') else 'Forecasted monthly consultations are estimates.') if forecast else (model_run or {}).get('error') or ('Model status: ' + model_run['forecast_status'] if model_run else METHOD_PENDING),
                  interpretation=LIMITATIONS, limitations=LIMITATIONS,
                  projected_ranking=RankingRepository(store).latest(dataset['dataset_signature']))
    report['disease_names'] = {b['icd10_block']: b['icd10_description'] for b in dataset['blocks']}
    with store.connect() as db:
        db.execute('INSERT INTO reports VALUES (?,?,?,?,?,?)', (report['report_id'], dataset['dataset_signature'], code, user['id'], json.dumps(report), now()))
        store.audit(user['id'], 'report_generation', report['report_id'], db)
        store.notify('report', 'Report generated', code, 'Reports', user_id=user['id'], record_id=report['report_id'], db=db)
    return report


def export_csv(report):
    output = io.StringIO(newline='')
    columns = ['dataset_signature', 'icd10_block', 'month', 'consultation_count', 'observation_status', 'forecast_label', 'is_prototype', 'methodology_status', 'forecast_note']
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    for row in report['historical_observations']:
        writer.writerow({**{k: row[k] for k in columns if k in row and k != 'month'}, 'month': f'{row["year"]}-{row["month_number"]:02}'})
    for row in (report.get('forecast') or {}).get('forecast_values', []):
        writer.writerow(dict(dataset_signature=report['dataset_signature'], icd10_block=report['block']['icd10_block'],
                             month=row['month'], consultation_count=row['consultation_count'], observation_status='forecast', forecast_label=report['forecast']['model_label'],
                             is_prototype=report['forecast']['is_prototype'], methodology_status=report['forecast']['methodology_status'], forecast_note=report['forecast_explanation']))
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
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>Antipolo monthly consultation report</title>'
            '<style>' + report_font_faces() + 'body{font:14px ' + FONT + ';max-width:1100px;margin:40px auto;padding:20px;color:#16334a}table{border-collapse:collapse;width:100%;font-size:12px}td,th{border:1px solid #ddd;padding:6px;text-align:left}pre{white-space:pre-wrap;overflow-wrap:anywhere}@media print{body{margin:0}}</style>'
            '<h1>' + esc(report['block']['icd10_block'] + ' · ' + report['block']['icd10_description']) + '</h1>'
            '<p>As of ' + esc(report['generated_at']) + ' · Source: ' + esc(report['source_file']) + '</p>'
            '<details><summary>Dataset reference</summary>' + esc(report['dataset_signature']) + '</details>'
            '<h2>Source and provenance</h2><pre>' + esc(json.dumps(report['provenance'], indent=2, ensure_ascii=False)) + '</pre>'
            '<p>Source file: ' + esc(report['source_file']) + '</p><h2>Coverage and data quality</h2><pre>' + esc(json.dumps(report['block'], indent=2)) + '</pre>'
            '<h2>Annual Top-5 history</h2>' + table([{**r, 'top5_present': 'Unknown' if r['status'] == 'city_report_unavailable' else r['top5_present']} for r in report['annual_history']])
            + '<h2>Historical monthly trend</h2>' + figure.to_html(full_html=False, include_plotlyjs=True)
            + '<h2>Data quality</h2><p>' + esc(' '.join(report['warnings'])) + '</p>' + table(report['source_annotations'])
            + '<h2>' + esc(forecast['model_label'] if forecast else 'Forecast') + '</h2><p>' + esc(readable_text(report['forecast_explanation'])) + '</p>' + forecast_context + table(forecast['forecast_values'] if forecast else [])
            + '<h2>Model performance</h2><pre>' + esc(json.dumps({k: forecast[k] for k in ('model_label', 'evaluation', 'warnings')} if forecast else {'status': report['model_status'], 'explanation': report['forecast_explanation']}, indent=2)) + '</pre>'
            + '<h2>' + ('Projected Top Five' if (report.get('projected_ranking') or {}).get('top_five_status') == 'available' else 'Projected Top Five unavailable') + '</h2>'
            + '<p>' + esc(PUBLIC_NOTICE if (report.get('projected_ranking') or {}).get('is_prototype') else '') + '</p>'
            + '<p>Forecast period: ' + esc(period) + '</p><details><summary>Ranking reference</summary>' + esc(ranking.get('forecast_run_group_id', 'Unavailable')) + '</details>'
            + table(ranking_rows((report.get('projected_ranking') or {}).get('top_five', [])))
            + '<h3>Complete projected ranking</h3>' + table(ranking_rows((report.get('projected_ranking') or {}).get('rankings', [])))
            + '<p>' + esc(RANKING_SCOPE) + '</p>'
            + '<p>' + esc(' '.join((report.get('projected_ranking') or {}).get('warnings', []))) + '</p>'
            + '<h2>Interpretation and limitations</h2><p>' + esc(report['limitations']) + '</p>'
            + '<h2>Monthly observations and availability</h2>' + table([{k: r[k] for k in ('year', 'month', 'consultation_count', 'observation_status')} for r in rows]) + '</html>')
