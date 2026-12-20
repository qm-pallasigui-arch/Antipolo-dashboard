"""Release preflight must fail safely and packages must exclude private state."""
import json
from pathlib import Path
import zipfile

import pytest

from dashboard.monthly import deployment
from tools.package_deployment import FONT_ASSETS, package


def environment():
    return dict(MONTHLY_DATABASE_URL='postgresql://app:private-password@db.example.test:5432/postgres',
                MONTHLY_DATABASE_SCHEMA='antipolo_app', MONTHLY_SECRET_KEY='a' * 64,
                MONTHLY_COOKIE_SECURE='1', PROTOTYPE_MODE='true')


@pytest.mark.parametrize('setting,value', [
    ('MONTHLY_DATABASE_URL', ''), ('MONTHLY_DATABASE_URL', 'invalid-private-password'),
    ('MONTHLY_DATABASE_URL', 'postgresql://app:secret@aws-0-region.pooler.supabase.com:6543/postgres'),
    ('MONTHLY_DATABASE_SCHEMA', 'public'), ('MONTHLY_DATABASE_SCHEMA', 'bad; schema'),
    ('MONTHLY_SECRET_KEY', 'short'), ('MONTHLY_COOKIE_SECURE', '0'),
    ('PROTOTYPE_MODE', 'false'), ('DASH_DEBUG', 'true'), ('PORT', '0'),
])
def test_preflight_rejects_unsafe_or_nonfunctional_launch_settings(setting, value):
    env = environment()
    env[setting] = value
    errors = deployment.validate_environment(env)
    assert errors
    assert 'private-password' not in json.dumps(errors)


def test_preflight_accepts_provisional_cloud_settings():
    assert deployment.validate_environment(environment()) == []


def test_missing_settings_skip_database_and_never_echo_secrets(monkeypatch, capsys):
    for name in environment():
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv('MONTHLY_SECRET_KEY', 'short-private-secret')
    monkeypatch.setattr(deployment, 'check_database', lambda _: pytest.fail('Invalid settings must not connect'))
    assert deployment.main(['--check-database']) == 1
    output = capsys.readouterr().out
    assert 'short-private-secret' not in output
    assert json.loads(output)['database_probe'] == 'not_run'


def test_database_driver_error_does_not_disclose_credentials(monkeypatch):
    import psycopg
    def failure(*args, **kwargs):
        raise RuntimeError('postgresql://app:private-password@db.example.test/postgres')
    monkeypatch.setattr(psycopg, 'connect', failure)
    assert 'private-password' not in json.dumps(deployment.check_database(environment()))
    assert deployment.check_database(environment())


@pytest.mark.parametrize('exists,allowed', [(True, True), (False, True), (True, False), (False, False)])
def test_database_probe_is_read_only_and_requires_schema_privileges(monkeypatch, exists, allowed):
    import psycopg
    queries = []
    values = iter([(1,), (exists,), (allowed,)])
    class Connection:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def execute(self, query, parameters=()):
            queries.append(query)
            return self
        def fetchone(self):
            return next(values)
    def connect(url, **options):
        assert options['sslmode'] == 'require'
        assert options['options'] == '-c default_transaction_read_only=on'
        return Connection()
    monkeypatch.setattr(psycopg, 'connect', connect)
    errors = deployment.check_database(environment())
    assert bool(errors) is not allowed
    assert all(query.startswith('SELECT ') for query in queries)


def test_source_package_excludes_credentials_data_and_archives(tmp_path):
    for name in ('Dockerfile', '.dockerignore', 'app.py', 'requirements.txt', 'requirements-forecast.txt',
                 'dashboard/monthly/ui.py', 'dashboard/assets/monthly.css', 'dashboard/assets/monthly-ui.js',
                 'dashboard/monthly/forecasting/track_b_v1.json',
                 '.env', '.aws/credentials', '.monthly/state.sqlite3', 'source.csv', 'archive/old.py',
                 'dashboard/.env', 'dashboard/__pycache__/cache.pyc'):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('fixture', encoding='utf-8')
    for name in FONT_ASSETS:
        path = tmp_path / 'dashboard' / 'assets' / 'fonts' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'font fixture')
    (path.parent / 'unused.otf').write_bytes(b'excluded font')
    output = tmp_path / 'release.zip'
    result = package(tmp_path, output)
    assert result['runtime_files'] == 9 + len(FONT_ASSETS)
    with zipfile.ZipFile(output) as archive:
        assert set(archive.namelist()) == {'Dockerfile', '.dockerignore', 'app.py', 'requirements.txt',
            'requirements-forecast.txt', 'dashboard/monthly/ui.py', 'dashboard/assets/monthly.css',
            'dashboard/assets/monthly-ui.js', 'dashboard/monthly/forecasting/track_b_v1.json',
            'release-manifest.json'} | {
                'dashboard/assets/fonts/' + name for name in FONT_ASSETS}
        assert len(json.loads(archive.read('release-manifest.json'))) == 9 + len(FONT_ASSETS)
    with pytest.raises(FileExistsError):
        package(tmp_path, output)

    buildspec = tmp_path / 'deploy' / 'buildspec.yml'
    buildspec.parent.mkdir()
    buildspec.write_text('version: 0.2\n', encoding='utf-8')
    (buildspec.parent / '.env').write_text('PRIVATE_SECRET=must-not-be-packaged', encoding='utf-8')
    cloud_output = tmp_path / 'cloud-build.zip'
    cloud = package(tmp_path, cloud_output, include_codebuild=True)
    assert cloud['runtime_files'] == 10 + len(FONT_ASSETS)
    with zipfile.ZipFile(cloud_output) as archive:
        assert 'deploy/buildspec.yml' in archive.namelist()
        assert 'deploy/.env' not in archive.namelist()
        assert archive.read('deploy/buildspec.yml') == buildspec.read_bytes()
        assert len(json.loads(archive.read('release-manifest.json'))) == 10 + len(FONT_ASSETS)

    (tmp_path / 'render.yaml').write_text('services: []\n', encoding='utf-8')
    render_output = tmp_path / 'render-build.zip'
    render = package(tmp_path, render_output, include_render=True)
    assert render['runtime_files'] == 10 + len(FONT_ASSETS)
    with zipfile.ZipFile(render_output) as archive:
        assert 'render.yaml' in archive.namelist()
        assert 'deploy/.env' not in archive.namelist()
        assert 'deploy/buildspec.yml' not in archive.namelist()


def test_existing_schema_gate_rejects_empty_target_without_creating_it(monkeypatch):
    import psycopg
    queries = []
    values = iter([(1,), (False,)])
    class Connection:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def execute(self, query, parameters=()):
            queries.append(query)
            return self
        def fetchone(self):
            return next(values)
    monkeypatch.setattr(psycopg, 'connect', lambda *args, **kwargs: Connection())
    errors = deployment.check_database(environment(), require_existing_schema=True)
    assert errors and 'schema is missing' in errors[0]
    assert len(queries) == 2 and all(q.startswith('SELECT ') for q in queries)


def test_existing_schema_flag_implies_probe_and_propagates_failure(monkeypatch, capsys):
    for name, value in environment().items():
        monkeypatch.setenv(name, value)
    def probe(env, *, require_existing_schema):
        assert require_existing_schema is True
        return ['Migration required.']
    monkeypatch.setattr(deployment, 'check_database', probe)
    assert deployment.main(['--require-existing-schema']) == 1
    assert json.loads(capsys.readouterr().out)['database_probe'] == 'failed'


def test_web_runtime_refuses_to_start_after_failed_preflight(monkeypatch):
    from dashboard.monthly import web_runtime
    monkeypatch.setattr(web_runtime, 'preflight', lambda flags: 1)
    monkeypatch.setattr(web_runtime.os, 'execv', lambda *args: pytest.fail('Must not start with invalid cloud settings'))
    assert web_runtime.main() == 1


def test_web_runtime_replaces_process_with_explicit_arguments(monkeypatch):
    from dashboard.monthly import web_runtime
    calls = []
    def preflight(flags):
        assert flags == ['--check-database', '--require-existing-schema']
        return 0
    monkeypatch.setattr(web_runtime, 'preflight', preflight)
    monkeypatch.setenv('PORT', '12345')
    monkeypatch.setattr(web_runtime.os, 'execv', lambda executable, args: calls.append((executable, args)))
    web_runtime.main()
    assert calls == [(web_runtime.sys.executable,
                      [web_runtime.sys.executable, '-m', 'gunicorn', 'app:server', '--bind',
                       '0.0.0.0:12345', '--workers', '1', '--threads', '2', '--timeout', '120'])]


def test_source_package_includes_track_b_specification(tmp_path):
    root = Path(__file__).resolve().parents[1]
    name = "dashboard/monthly/forecasting/track_b_v1.json"
    output = tmp_path / "track-b-release.zip"
    package(root, output)
    with zipfile.ZipFile(output) as archive:
        assert archive.read(name) == (root / name).read_bytes()
        assert name in json.loads(archive.read("release-manifest.json"))
