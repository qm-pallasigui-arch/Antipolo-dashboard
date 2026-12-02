"""Measure local polling SQL and callback costs using only synthetic SQLite data."""
from contextlib import contextmanager
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dash import Dash
from dashboard.monthly.repositories.batch_repository import BatchRepository
from dashboard.monthly.store import Store
from dashboard.monthly.ui import install
from tests import test_monthly_system as acceptance


def main():
    result = {'scope': 'Synthetic SQLite; timed HTTP callbacks, not browser/network or PostgreSQL latency'}
    with tempfile.TemporaryDirectory(prefix='monthly-polling-') as directory:
        store = Store(Path(directory) / 'state.sqlite3', is_prototype=True)
        admin, _ = acceptance.users.__wrapped__(store)
        dataset = acceptance.activate(store, admin)
        app = Dash(__name__)
        install(app, store)
        client = app.server.test_client()
        acceptance.login(client)
        original = store.connect
        counts = {'connections': 0, 'statements': 0}

        @contextmanager
        def measured():
            counts['connections'] += 1
            with original() as db:
                def trace(_):
                    counts['statements'] += 1
                db.set_trace_callback(trace)
                yield db
        store.connect = measured

        def sample(label, operation):
            operation()  # Warm caches and previous-state token before steady-state sampling.
            counts.update(connections=0, statements=0)
            durations = []
            for _ in range(20):
                start = time.perf_counter()
                operation()
                durations.append((time.perf_counter() - start) * 1000)
            result[label] = {**{k + '_per_call': v / 20 for k, v in counts.items()},
                             'median_ms': round(statistics.median(durations), 2),
                             'max_ms': round(max(durations), 2)}

        key = next(k for k in app.callback_map if 'm-generation-summary.children' in k)
        callback = app.callback_map[key]
        previous = None
        interval = next(c.interval for c in app.layout._traverse() if getattr(c, 'id', None) == 'm-batch-poll')

        def poll():
            nonlocal previous, interval
            values = {'m-batch-poll': 1, 'm-revision': 0, 'm-stop-feedback': None, 'm-page': 'Forecasting'}
            response = client.post('/_dash-update-component', json={
                'output': key,
                'outputs': [{'id': o.component_id, 'property': o.component_property} for o in callback['output']],
                'inputs': [{**i, 'value': values[i['id']]} for i in callback['inputs']],
                'state': [{'id': 'm-batch-state', 'property': 'data', 'value': previous}],
                'changedPropIds': ['m-batch-poll.n_intervals']})
            assert response.status_code == 200
            data = response.get_json()['response']
            previous = data.get('m-batch-state', {}).get('data', previous)
            interval = data.get('m-batch-poll', {}).get('interval', interval)

        repo = BatchRepository(store)
        sample('browser_no_batch', poll)
        result['browser_no_batch']['interval_ms'] = interval
        batch = repo.claim(dataset['dataset_signature'], queued=True, actor_id=admin['id'])
        sample('browser_queued', poll)
        result['browser_queued']['interval_ms'] = interval
        batch = repo.take_next()
        sample('browser_running', poll)
        result['browser_running']['interval_ms'] = interval
        repo.update(batch, status='failed', error='Synthetic terminal status', finished=time.time())
        sample('browser_terminal', poll)
        result['browser_terminal']['interval_ms'] = interval
        sample('worker_idle_queue_scan', repo.take_next)
        batch = repo.claim(dataset['dataset_signature'])

        def supervise():
            repo.get(batch['id'])
            with store.connect() as db:
                db.execute("SELECT signature FROM datasets WHERE state='active'").fetchone()
        sample('worker_active_supervision', supervise)
        sample('general_state_read', lambda: store.state_token(admin))
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / '.artifacts/polling.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
