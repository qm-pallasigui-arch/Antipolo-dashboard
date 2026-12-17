"""Descriptive explanations of saved evidence; never a model or risk rating."""
from datetime import date
from math import isfinite

from .forecasting.config import CANDIDATE_BLOCKS
from .components import format_number


def forecast_explanation(dataset, code, run, horizon=12):
    """Describe the selected chart window while retaining the full-period total."""
    if not run or run.get('forecast_status') != 'hybrid_completed':
        return 'No completed forecast for the latest compatible attempt. Review its saved status before interpreting results.'
    values = run.get('forecast_values', [])
    if len(values) != 12:
        return 'The saved forecast does not contain twelve months; a full-period interpretation is unavailable.'
    full_total = sum(r['consultation_count'] for r in values)
    horizon = horizon if horizon in (3, 6, 12) else 12
    values = values[:horizon]
    block = next(b for b in dataset['blocks'] if b['icd10_block'] == code)
    counts = [r['consultation_count'] for r in values]
    displayed = [round(value, 1) for value in counts]
    differences = [b - a for a, b in zip(displayed, displayed[1:])]
    direction = ('stays constant' if all(d == 0 for d in differences) else
                 'rises or stays level each month' if all(d >= 0 for d in differences) else
                 'falls or stays level each month' if all(d <= 0 for d in differences) else
                 'fluctuates, with both increases and decreases')
    month_label = lambda row: date.fromisoformat(row['month'] + '-01').strftime('%b %Y')
    text = (f'{code} - {block["icd10_description"]}: {values[0]["month"]} to {values[-1]["month"]} '
            f'({horizon} months shown), totaling {sum(counts):,.1f} estimated consultations. '
            f'Across the forecast months, the projection shown by amber diamonds {direction}. '
            f'It starts at {counts[0]:,.1f} in {month_label(values[0])} and ends at {counts[-1]:,.1f} in {month_label(values[-1])}. ')
    if min(displayed) != max(displayed):
        low, high = displayed.index(min(displayed)), displayed.index(max(displayed))
        text += (f'The lowest displayed estimate is {displayed[low]:,.1f} (first reached in {month_label(values[low])}); '
                 f'the highest is {displayed[high]:,.1f} (first reached in {month_label(values[high])}). ')
    if horizon != 12:
        text += f'The full twelve-month forecast totals {full_total:,.1f} estimated consultations. '
    text += '\n\n'
    # Compare matching calendar months only when every preceding-year count is known.
    observations = {(r['year'], r['month_number']): r['consultation_count']
                    for r in dataset['observations'] if r['icd10_block'] == code}
    previous = [(int(r['month'][:4]) - 1, int(r['month'][5:7])) for r in values]
    prior = [observations.get(key) for key in previous]
    if all(value is not None for value in prior):
        total = sum(prior)
        difference = round(sum(counts) - total, 1) or 0.0
        text += (f'The same {horizon} calendar months one year earlier ({previous[0][0]}-{previous[0][1]:02} '
                 f'to {previous[-1][0]}-{previous[-1][1]:02}) recorded {total:,.0f} consultations; '
                 f'the projected difference is {difference:+,.1f}. ')
    else:
        text += 'A prior-year total comparison is unavailable because one or more matching months are unknown. '
    text += ('\n\nRead the chart: teal circles show recorded consultations; open diamonds identify reported zeros. '
             'Amber diamonds show model estimates; slate squares show the Prophet comparison when available. '
             'A dashed join links the last observation to the first estimate only when those months are consecutive. '
             'It marks the change from recorded data to estimates, not an extra observation. Genuine reporting gaps stay open. '
             '\n\nMethodology: ' + str(run.get('methodology_status', 'not recorded')) + '. '
             'These are consultation estimates, not an outbreak prediction, confirmed cases or unique people. '
             'No validated confidence level is supplied. Reporting gaps and provisional model choices limit interpretation.')
    return text


def group_summary(store, dataset):
    """Include unsuccessful and absent candidates; never substitute an older success."""
    runs = store.latest_model_runs(dataset['dataset_signature'], CANDIDATE_BLOCKS)
    names = {b['icd10_block']: b['icd10_description'] for b in dataset['blocks']}
    rows = []
    for code in CANDIDATE_BLOCKS:
        run = runs.get(code) or {}
        values = run.get('forecast_values', []) if run.get('forecast_status') == 'hybrid_completed' else []
        observations = [r for r in dataset['observations'] if r['icd10_block'] == code and r['consultation_count'] is not None]
        rows.append(dict(icd10_block=code, icd10_description=names.get(code, 'Not represented in this upload'),
            reported_months=len(observations), observed_total=sum(r['consultation_count'] for r in observations) if observations else None,
            status=run.get('forecast_status', 'not_run'), forecast_period=f'{values[0]["month"]} to {values[-1]["month"]}' if values else 'Unavailable',
            projected_total=sum(r['consultation_count'] for r in values) if len(values) == 12 else None,
            methodology_status=run.get('methodology_status', 'not_run')))
    return rows


def metric_reference(run, key):
    """Show saved reference values without assigning unapproved quality grades."""
    evaluation = (run or {}).get('evaluation') or {}
    if evaluation.get('status') != 'completed':
        return 'Unavailable until an evaluation is completed.'
    if key == 'mase':
        scale = evaluation.get('mase_scale')
        lag = ((run or {}).get('configuration') or {}).get('mase_season_months')
        if not (isinstance(scale, (int, float)) and isfinite(scale) and scale > 0
                and isinstance(lag, int) and lag > 0):
            return 'Unavailable: the saved training scale or calendar lag is not verified.'
        return ('Below 1 = less error than the training reference scale; '
                '1 = equal; above 1 = more error. These are comparisons, not quality grades.')
    baseline = (evaluation.get('prophet') or {}).get(key)
    if not isinstance(baseline, (int, float)) or not isfinite(baseline) or baseline < 0:
        return '0 = no error on evaluated observations. Prophet comparison unavailable; no approved quality cutoffs.'
    return (f'0 = no error on evaluated observations. Prophet {key.upper()} = {format_number(baseline, key)} consultations. '
            'Below / equal to / above that value means less / equal / more error on the same observations. '
            'No approved good/acceptable/poor cutoffs.')


def metric_interpretation(run, observations=()):
    evaluation = (run or {}).get('evaluation') or {}
    notes = [
        'MAE is the average absolute prediction error in consultations. RMSE is also in consultations and gives larger errors more weight. Neither has a universal good/poor cutoff.',
        'Compare Prophet and hybrid errors on the same held-out observations. A lower error in this evaluation does not establish future accuracy or practical benefit.',
    ]
    if evaluation.get('status') != 'completed':
        return notes + ['Evaluation unavailable: ' + evaluation.get('reason', 'No completed evaluation is saved.')]
    actual = evaluation.get('actual', [])
    if actual:
        notes.append(f'The {len(actual)} evaluated observations average {sum(actual)/len(actual):,.1f} consultations and range from {min(actual):,.1f} to {max(actual):,.1f}; interpret errors in this context.')
    scale = evaluation.get('mase_scale')
    lag = (run.get('configuration') or {}).get('mase_season_months')
    if isinstance(scale, (int, float)) and isfinite(scale) and scale > 0 and isinstance(lag, int) and lag > 0:
        notes.append(f'MASE scale: {scale:,.3f} consultations, using mean absolute differences between observed training months {lag} calendar months apart. MASE below 1 means lower error than this training reference scale; 1 means equal and above 1 means higher. This is not a direct held-out naive-model comparison.')
    else:
        notes.append('MASE reference cannot be fully verified from this saved run: its positive scaling denominator or configured calendar lag is unavailable. Do not apply the 1.0 reference.')
    cutoff = evaluation.get('train_end')
    dates = sorted(date(r['year'], r['month_number'], 1).isoformat() for r in observations
                   if r['consultation_count'] is not None and cutoff and date(r['year'], r['month_number'], 1).isoformat() <= cutoff)
    notes.append(f'Training observations: {dates[0]} to {cutoff}.' if dates else 'Training start is unavailable in this view; saved training end: ' + str(cutoff or 'unavailable') + '.')
    months = evaluation.get('test_months', [])
    if months:
        notes.append(f'Evaluation: {months[0]} to {months[-1]}; missing calendar months are not observations.')
    notes.append('Methodology: ' + str(run.get('methodology_status', evaluation.get('methodology_status', 'not recorded'))) + '.')
    return notes
