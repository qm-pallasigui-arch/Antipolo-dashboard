"""Exercise cleanup only inside a synthetic repository, never the workspace."""
from pathlib import Path
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which('powershell') or shutil.which('pwsh')
pytestmark = pytest.mark.skipif(not POWERSHELL or not shutil.which('git'), reason='PowerShell and Git required')


def prepare(tmp_path):
    subprocess.run(['git', 'init', '--quiet', str(tmp_path)], check=True)
    for name in ('dashboard', 'tests', 'tools'):
        (tmp_path / name).mkdir()
    script = tmp_path / 'tools/clean_generated.ps1'
    shutil.copyfile(ROOT / 'tools/clean_generated.ps1', script)
    return script


def run_cleaner(script):
    return subprocess.run([POWERSHELL, '-NoProfile', '-File', str(script), '-Apply'],
                          cwd=script.parent.parent, capture_output=True, text=True)


def test_cleanup_preserves_recovery_and_release_files(tmp_path):
    script = prepare(tmp_path)
    preserved = ['.artifacts/deployment/private-migration/backup.sqlite3',
                 '.artifacts/deployment/render-release/source.py',
                 '.monthly/state.sqlite3', '.venv/marker', 'archive/marker']
    disposable = ['.pytest_cache/marker', 'dashboard/__pycache__/marker']
    for name in preserved + disposable:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('synthetic fixture', encoding='utf-8')
    result = run_cleaner(script)
    assert result.returncode == 0, result.stderr
    assert all((tmp_path / name).read_text(encoding='utf-8') == 'synthetic fixture' for name in preserved)
    assert all(not (tmp_path / name).exists() for name in disposable)


def test_cleanup_refuses_tracked_cache_before_deleting(tmp_path):
    script = prepare(tmp_path)
    path = tmp_path / '.pytest_cache/keep.txt'
    path.parent.mkdir()
    path.write_text('tracked fixture', encoding='utf-8')
    subprocess.run(['git', '-C', str(tmp_path), 'add', '.pytest_cache/keep.txt'], check=True)
    result = run_cleaner(script)
    assert result.returncode != 0
    assert 'containing tracked files' in result.stderr
    assert path.read_text(encoding='utf-8') == 'tracked fixture'
