"""Read-only preflight for the provisional hosted Supabase release.

Run with python -m dashboard.monthly.deployment [--check-database].
No tables, accounts or datasets are created, and secrets are never printed.
"""
import argparse
import json
import os
import re


def validate_environment(env):
    errors = []
    url = env.get('MONTHLY_DATABASE_URL', '')
    if not url or 'REPLACE_' in url:
        errors.append('Set MONTHLY_DATABASE_URL to the private Supabase database connection string.')
    else:
        from psycopg.conninfo import conninfo_to_dict
        try:
            connection = conninfo_to_dict(url)
            if not connection.get('host') or not connection.get('dbname') or not connection.get('user'):
                errors.append('MONTHLY_DATABASE_URL must identify the database host, database and user.')
            if connection.get('host', '').endswith('.pooler.supabase.com') and connection.get('port') == '6543':
                errors.append('Use the Supabase session pooler or direct connection, not the transaction pooler.')
        except Exception:
            errors.append('MONTHLY_DATABASE_URL is not a valid PostgreSQL connection string.')
    schema = env.get('MONTHLY_DATABASE_SCHEMA', 'antipolo_app')
    if not re.fullmatch(r'[a-z][a-z0-9_]{0,62}', schema) or schema == 'public':
        errors.append('MONTHLY_DATABASE_SCHEMA must name a private application schema.')
    secret = env.get('MONTHLY_SECRET_KEY', '')
    if len(secret) < 32 or 'REPLACE_' in secret:
        errors.append('Set MONTHLY_SECRET_KEY to a random persistent secret of at least 32 characters.')
    if env.get('MONTHLY_COOKIE_SECURE') != '1':
        errors.append('Set MONTHLY_COOKIE_SECURE=1 and serve the deployed app over HTTPS.')
    if env.get('PROTOTYPE_MODE', 'true').lower() != 'true':
        errors.append('Keep PROTOTYPE_MODE=true; an approved final forecasting workflow is not implemented.')
    if env.get('DASH_DEBUG', 'false').lower() in ('1', 'true', 'yes'):
        errors.append('Disable DASH_DEBUG for the hosted release.')
    try:
        if not 1 <= int(env.get('PORT', '8050')) <= 65535:
            raise ValueError
    except ValueError:
        errors.append('PORT must be an integer between 1 and 65535.')
    return errors


def check_database(env, *, require_existing_schema=False):
    """Probe connectivity and schema privileges without initializing Store."""
    import psycopg
    schema = env.get('MONTHLY_DATABASE_SCHEMA', 'antipolo_app')
    try:
        with psycopg.connect(env['MONTHLY_DATABASE_URL'], sslmode='require', connect_timeout=10,
                             options='-c default_transaction_read_only=on') as db:
            db.execute('SELECT 1').fetchone()
            exists = db.execute('SELECT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname=%s)', (schema,)).fetchone()[0]
            if require_existing_schema and not exists:
                return ['Application schema is missing. Import and verify the migration before starting this release.']
            if exists:
                allowed = db.execute("SELECT has_schema_privilege(current_user, %s, 'USAGE') "
                                     "AND has_schema_privilege(current_user, %s, 'CREATE')", (schema, schema)).fetchone()[0]
            else:
                allowed = db.execute("SELECT has_database_privilege(current_user, current_database(), 'CREATE')").fetchone()[0]
            if not allowed:
                return ['Database connection succeeded, but the role lacks application-schema initialization privileges.']
    except Exception:
        # Driver errors can embed connection strings/credentials; keep diagnostics private.
        return ['Database probe failed. Check the connection secret, network access, SSL and database role.']
    return []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-database', action='store_true', help='Also perform a read-only SSL database probe.')
    parser.add_argument('--require-existing-schema', action='store_true',
                        help='Probe the database and refuse a missing schema; migration verification remains separate.')
    args = parser.parse_args(argv)
    errors = validate_environment(os.environ)
    probed = (args.check_database or args.require_existing_schema) and not errors
    if probed:
        errors.extend(check_database(os.environ, require_existing_schema=args.require_existing_schema))
    print(json.dumps({'status': 'blocked' if errors else 'passed',
                      'database_probe': 'passed' if probed and not errors else 'failed' if probed else 'not_run',
                      'errors': errors,
                      'scope': 'Configuration and optional connectivity only; deployment, table permissions, worker execution and models need live acceptance.'}, indent=2))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
