"""Snapshot local state, then explicitly import it into a NEW Supabase schema.

No source rows are changed. Run backup while local web/worker writes are stopped.
The apply step uses MONTHLY_DATABASE_URL and MONTHLY_DATABASE_SCHEMA privately.
"""
import argparse
import base64
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TABLES = ('users', 'sessions', 'login_failures', 'datasets', 'notifications',
          'notification_reads', 'audit', 'notes', 'forecasts', 'forecast_values',
          'forecast_batches', 'forecast_batch_history', 'rankings', 'reports',
          'mfa_credentials', 'mfa_challenges', 'mfa_recovery_codes', 'mfa_failures')


def digest_rows(rows):
    def encode(value):
        if isinstance(value, (bytes, memoryview)):
            return {'bytes': base64.b64encode(bytes(value)).decode('ascii')}
        return value
    serialized = sorted(json.dumps([encode(v) for v in row], ensure_ascii=False, allow_nan=False,
                                   separators=(',', ':')) for row in rows)
    return hashlib.sha256('\n'.join(serialized).encode('utf-8')).hexdigest()


def read_snapshot(path):
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)) as db:
        if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or db.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('Source integrity checks failed; retain the source and inspect it before migration.')
        actual = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
        if actual not in (set(TABLES), set(TABLES) - {'mfa_credentials', 'mfa_challenges', 'mfa_recovery_codes', 'mfa_failures'}):
            raise ValueError('Source schema differs from the supported application schema; no tables may be silently omitted.')
        for (payload,) in db.execute('SELECT payload FROM forecast_batches'):
            if json.loads(payload)['status'] in ('queued', 'running', 'cancelling'):
                raise ValueError('Resolve queued/running/cancelling forecasts and stop local writers before migration.')
        data = {}
        for table in TABLES:
            if table not in actual:
                continue  # Supported pre-MFA snapshot; target initializes the new tables empty.
            columns = db.execute(f'PRAGMA table_info("{table}")').fetchall()
            rows = db.execute(f'SELECT * FROM "{table}"').fetchall()
            data[table] = dict(columns=[c[1] for c in columns], rows=rows,
                               integer_id=any(c[1] == 'id' and c[2].upper() == 'INTEGER' and c[5] for c in columns))
        return data


def inventory(data):
    return {table: {'rows': len(record['rows']), 'sha256': digest_rows(record['rows'])}
            for table, record in data.items()}


def snapshot(source, destination):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Refuse missing sources and existing destinations; never replace a prior backup.
    with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)) as original:
        with destination.open('xb'):
            pass
        with closing(sqlite3.connect(destination)) as backup:
            original.backup(backup)
    return inventory(read_snapshot(destination))


def apply_snapshot(path, env):
    from dashboard.monthly.deployment import validate_environment
    from dashboard.monthly.store import Store
    import psycopg
    from psycopg import sql
    errors = validate_environment(env)
    if errors:
        raise ValueError('Cloud preflight failed: ' + ' '.join(errors))
    schema = env.get('MONTHLY_DATABASE_SCHEMA', 'antipolo_app')
    if not re.fullmatch(r'[a-z][a-z0-9_]{0,62}', schema) or schema == 'public':
        raise ValueError('A new private schema is required.')
    data = read_snapshot(path)
    url = env['MONTHLY_DATABASE_URL']
    # Refuse any pre-existing schema, even one that appears empty. Rollback never
    # deletes target schemas or overwrites existing accounts/datasets.
    with psycopg.connect(url, sslmode='require', connect_timeout=15) as db:
        if db.execute('SELECT 1 FROM pg_namespace WHERE nspname=%s', (schema,)).fetchone():
            raise ValueError('Target schema already exists. Select a new private migration schema.')
        db.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
    # Initialize with the same DDL as the application; do not reimplement schema types.
    import os
    previous = os.environ.get('MONTHLY_DATABASE_SCHEMA')
    try:
        os.environ['MONTHLY_DATABASE_SCHEMA'] = schema
        Store(Path(path).parent / 'cloud-placeholder.sqlite3', database_url=url, is_prototype=True)
    finally:
        if previous is None:
            os.environ.pop('MONTHLY_DATABASE_SCHEMA', None)
        else:
            os.environ['MONTHLY_DATABASE_SCHEMA'] = previous
    with psycopg.connect(url, sslmode='require', connect_timeout=15) as db:
        names = {table: sql.Identifier(schema, table) for table in TABLES}
        # Supabase can default to legacy float formatting. Preserve every digit
        # during text-protocol reads so checksum verification stays exact.
        db.execute('SET LOCAL extra_float_digits = 3')
        db.execute(sql.SQL('LOCK TABLE {} IN ACCESS EXCLUSIVE MODE').format(sql.SQL(', ').join(names.values())))
        for table, record in data.items():
            name = names[table]
            if db.execute(sql.SQL('SELECT 1 FROM {} LIMIT 1').format(name)).fetchone():
                raise ValueError('Target is not empty. Import stopped without overwriting records.')
            cursor = db.execute(sql.SQL('SELECT * FROM {} LIMIT 0').format(name))
            if [c.name for c in cursor.description] != record['columns']:
                raise ValueError('Source and target column layouts differ; explicit migration mapping is required.')
            query = sql.SQL('INSERT INTO {} ({}) VALUES ({})').format(name,
                sql.SQL(', ').join(map(sql.Identifier, record['columns'])),
                sql.SQL(', ').join(sql.Placeholder() for _ in record['columns']))
            with db.cursor() as cursor:
                cursor.executemany(query, record['rows'])
        verified = {}
        for table, record in data.items():
            rows = db.execute(sql.SQL('SELECT * FROM {}').format(names[table])).fetchall()
            verified[table] = {'rows': len(rows), 'sha256': digest_rows(rows)}
            if verified[table] != inventory({table: record})[table]:
                raise ValueError(f'Post-import content verification failed for {table}; imported rows will be rolled back.')
            if record['integer_id']:
                maximum = db.execute(sql.SQL('SELECT MAX(id) FROM {}').format(names[table])).fetchone()[0]
                sequence = db.execute('SELECT pg_get_serial_sequence(%s, %s)', (names[table].as_string(db), 'id')).fetchone()[0]
                if not sequence:
                    raise ValueError('Target identity sequence is missing.')
                db.execute('SELECT setval(%s::regclass, %s, %s)', (sequence, max(maximum or 1, 1), maximum is not None))
    return verified


def main():
    import os
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    backup = sub.add_parser('backup')
    backup.add_argument('--source', type=Path, default=ROOT / '.monthly/state.sqlite3')
    backup.add_argument('--output', type=Path, required=True)
    migrate = sub.add_parser('apply')
    migrate.add_argument('--snapshot', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = snapshot(args.source, args.output) if args.command == 'backup' else apply_snapshot(args.snapshot, os.environ)
        print(json.dumps({'status': 'verified', 'operation': args.command, 'tables': result}, indent=2))
    except ValueError as exc:
        # Only our controlled validation messages are public, never driver details.
        print(json.dumps({'status': 'blocked', 'reason': str(exc)}))
        return 1
    except Exception:
        print(json.dumps({'status': 'blocked', 'reason': 'Migration operation failed. Preserve the snapshot; check private configuration, permissions and connectivity. No source records were changed.'}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
