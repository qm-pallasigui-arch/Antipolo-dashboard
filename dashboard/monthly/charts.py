"""Shared chart theme and availability semantics for pages and reports."""
import plotly.graph_objects as go
from math import isfinite
from .components import STATUS_LABELS as LABELS
from .typography import FONT

SERIES_STYLES = {
    'actual': dict(color='#17685f', dash='solid'),
    'prophet_predictions': dict(color='#627d98', dash='dot'),
    'hybrid_predictions': dict(color='#b96723', dash='dash'),
}
AVAILABILITY_COLORS = {'city_report_unavailable': '#b8c4d4', 'outside_annual_top5': '#e8c688'}
CHART_TEXT = '#17324d'


def style_chart(figure):
    """Use the same existing typography and semantic series palette in all views."""
    figure.update_layout(template='plotly_white', font={'family': FONT, 'size': 14, 'color': CHART_TEXT})
    figure.update_layout(legend={'font': {'size': 14, 'color': CHART_TEXT}, 'itemsizing': 'constant',
                                'traceorder': 'grouped', 'groupclick': 'togglegroup'})
    return figure


def calendar_line(months, values):
    """Insert display-only nulls so absent months cannot become connected lines."""
    by_month = {str(month)[:7]: value for month, value in zip(months, values)}
    if not by_month:
        return [], []
    first, last = min(by_month), max(by_month)
    year, month = map(int, first.split('-'))
    dates, counts = [], []
    while f'{year}-{month:02}' <= last:
        key = f'{year}-{month:02}'
        dates.append(key + '-01')
        counts.append(by_month.get(key))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return dates, counts


def evaluation_figure(evaluation):
    """Held-out values with the same responsive legend and margins as trend charts."""
    figure = go.Figure()
    for label, key, symbol in [('Observed', 'actual', 'circle'), ('Prophet baseline', 'prophet_predictions', 'square'), ('Hybrid prototype', 'hybrid_predictions', 'diamond')]:
        dates, counts = calendar_line(evaluation['test_months'], evaluation[key])
        figure.add_trace(go.Scatter(x=dates, y=counts, mode='lines+markers', connectgaps=False,
                                   name=label, line=SERIES_STYLES[key], marker={'symbol': symbol},
                                   legendgroup='observed' if key == 'actual' else 'predictions',
                                   legendgrouptitle_text='Recorded data' if key == 'actual' else 'Held-out predictions'))
    figure.update_layout(xaxis_title='Held-out month', yaxis_title='Consultations', height=500,
                         legend={'orientation': 'h', 'y': -0.3, 'x': 0, 'xanchor': 'left'},
                         margin={'t': 24, 'b': 160, 'l': 24, 'r': 24})
    figure.update_xaxes(automargin=True)
    figure.update_yaxes(automargin=True)
    return style_chart(figure)


def trend_figure(dataset, code, forecast=None, focus_forecast=False):
    rows = sorted([r for r in dataset['observations'] if r['icd10_block'] == code], key=lambda r: (r['year'], r['month_number']))
    dates = [f'{r["year"]}-{r["month_number"]:02}-01' for r in rows]
    line_dates, line_counts = calendar_line(dates, [r['consultation_count'] for r in rows])
    figure = go.Figure(go.Scatter(x=line_dates, y=line_counts,
        mode='lines+markers', connectgaps=False, name='Historical consultations', line=SERIES_STYLES['actual'],
        marker={'symbol': 'circle', 'size': 7}, legendgroup='history', legendgrouptitle_text='Recorded data',
        hovertemplate='%{x|%b %Y}<br>%{y:,.0f} recorded consultations<extra></extra>'))
    for status, symbol, color in [('observed_zero', 'diamond-open', SERIES_STYLES['actual']['color'])]:
        selected = [(d, r) for d, r in zip(dates, rows) if r['observation_status'] == status]
        if not selected:
            continue
        figure.add_trace(go.Scatter(x=[d for d, _ in selected], y=[r['consultation_count'] for _, r in selected],
            mode='markers', name=LABELS[status], legendgroup='history', marker={'symbol': symbol, 'color': color, 'size': 7}, hovertemplate='%{x|%b %Y}<br>%{y:,.0f} consultations<extra>' + LABELS[status] + '</extra>'))
    for status, color in AVAILABILITY_COLORS.items():
        for year in range(2016, 2026):
            if any(r['year'] == year and r['observation_status'] == status for r in rows):
                figure.add_vrect(x0=f'{year}-01-01', x1=f'{year + 1}-01-01', fillcolor=color, opacity=.24, line_width=0, layer='below',
                                 annotation_text='Report unavailable' if status == 'city_report_unavailable' else 'Outside Top Five',
                                 annotation_position='top left', annotation_textangle=-90)
        if not any(r['observation_status'] == status for r in rows):
            continue
        figure.add_trace(go.Scatter(x=[None], y=[None], mode='markers', marker={'color': color, 'symbol': 'square',
                                                                                      'line': {'color': CHART_TEXT, 'width': 1}},
                                   legendgroup='availability', legendgrouptitle_text='Data availability',
                                   name='Report unavailable' if status == 'city_report_unavailable' else 'Outside annual Top 5'))
    if forecast:
        values = forecast['forecast_values']
        if has_intervals(values):
            x = [r['month'] + '-01' for r in values]
            figure.add_trace(go.Scatter(x=x, y=[r['upper'] for r in values], mode='lines', line={'width': 0}, legendgroup='forecast', showlegend=False, hoverinfo='skip'))
            figure.add_trace(go.Scatter(x=x, y=[r['lower'] for r in values], mode='lines', line={'width': 0}, fill='tonexty', fillcolor='rgba(185,103,35,0.18)', legendgroup='forecast', legendgrouptitle_text='Forecast estimates', name='Prediction interval', hovertemplate='%{x|%b %Y}<br>Lower bound: %{y:,.1f}<extra>Prediction interval</extra>'))
        if len(forecast.get('baseline_forecast', [])) == len(values):
            figure.add_trace(go.Scatter(x=[r['month'] + '-01' for r in values], y=forecast['baseline_forecast'],
                mode='lines+markers', marker={'symbol': 'square'}, name='Prophet baseline (prototype)',
                legendgroup='forecast', legendgrouptitle_text='Forecast estimates', line=SERIES_STYLES['prophet_predictions']))
        figure.add_trace(go.Scatter(x=[r['month'] + '-01' for r in values], y=[r['consultation_count'] for r in values],
            mode='lines+markers', marker={'symbol': 'diamond'}, name='Estimated consultations',
            legendgroup='forecast', legendgrouptitle_text='Forecast estimates', line=SERIES_STYLES['hybrid_predictions'], hovertemplate='%{x|%b %Y}<br>%{y:,.1f} estimated consultations<extra></extra>'))
        if values:
            first = values[0]['month'] + '-01'
            year, month = map(int, values[0]['month'].split('-'))
            previous = (year - 1, 12) if month == 1 else (year, month - 1)
            anchor = next((row for row in rows if (row['year'], row['month_number']) == previous
                           and row['observation_status'] in ('observed', 'observed_zero')
                           and row['consultation_count'] is not None), None)
            if anchor:
                figure.add_trace(go.Scatter(x=[f'{previous[0]}-{previous[1]:02}-01', first],
                    y=[anchor['consultation_count'], values[0]['consultation_count']], mode='lines',
                    name='Observed-to-forecast transition', line=SERIES_STYLES['hybrid_predictions'],
                    legendgroup='forecast', showlegend=False, hoverinfo='skip'))
            figure.add_shape(type='line', x0=first, x1=first, y0=0, y1=1, yref='paper',
                             line=SERIES_STYLES['hybrid_predictions'])
            figure.add_annotation(x=first, y=1, yref='paper', text='Forecast starts',
                                  showarrow=False, yanchor='bottom', font={'color': CHART_TEXT})
    figure.update_layout(template='plotly_white', xaxis_title='Calendar date', yaxis_title='Consultations',
                         font={'family': FONT, 'size': 14, 'color': CHART_TEXT},
                         legend={'orientation': 'h', 'y': -0.3}, margin={'t': 40, 'b': 160, 'l': 24, 'r': 24}, height=500)
    figure.update_yaxes(automargin=True, tickformat=',.0f')
    figure.update_xaxes(automargin=True)
    if focus_forecast and forecast and forecast['forecast_values']:
        first, last = forecast['forecast_values'][0]['month'], forecast['forecast_values'][-1]['month']
        recent = [f'{int(first[:4]) - 1}{first[4:]}-01', last + '-28']
        figure.update_xaxes(range=recent)
    return style_chart(figure)


def has_intervals(values):
    return bool(values) and all(isinstance(r.get(k), (int, float)) and isfinite(r[k]) for r in values for k in ('lower', 'upper', 'consultation_count')) and all(r['lower'] <= r['consultation_count'] <= r['upper'] for r in values)

