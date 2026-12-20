"""Create an allowlisted source ZIP for cloud builds, without credentials or data."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FONT_ASSETS = ('Esphimere-Regular.otf', 'Esphimere-SemiBold.otf', 'Esphimere-Bold.otf',
               'Esphimere-Italic.otf', 'Esphimere-SemiBoldItalic.otf', 'Esphimere-BoldItalic.otf', 'README.txt')


def release_files(root):
    root = root.resolve()
    files = [root / name for name in ('Dockerfile', '.dockerignore', 'app.py', 'requirements.txt', 'requirements-forecast.txt')]
    files.extend(path for path in (root / 'dashboard').rglob('*')
                 if path.is_file() and path.suffix in ('.py', '.css', '.js') and '__pycache__' not in path.parts)
    # The frozen Track B specification is required runtime configuration.
    files.append(root / 'dashboard' / 'monthly' / 'forecasting' / 'track_b_v1.json')
    # Include only the selected interface fonts and their author's usage note.
    files.extend(root / 'dashboard' / 'assets' / 'fonts' / name for name in FONT_ASSETS)
    for path in files:
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError('Release sources must be regular files inside the project.')
    return sorted(files)


def package(root, output, *, include_codebuild=False, include_render=False):
    files = release_files(root)
    if include_codebuild:
        buildspec = root / 'deploy' / 'buildspec.yml'
        if not buildspec.is_file() or buildspec.is_symlink() or not buildspec.resolve().is_relative_to(root.resolve()):
            raise ValueError('CodeBuild packaging requires the project buildspec.')
        files.append(buildspec)
    if include_render:
        blueprint = root / 'render.yaml'
        if not blueprint.is_file() or blueprint.is_symlink() or not blueprint.resolve().is_relative_to(root.resolve()):
            raise ValueError('Render packaging requires the project blueprint.')
        files.append(blueprint)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive mode preserves previous release artifacts instead of overwriting them.
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        manifest = {}
        for path in files:
            name = path.relative_to(root).as_posix()
            data = path.read_bytes()
            manifest[name] = hashlib.sha256(data).hexdigest()
            archive.writestr(name, data)
        archive.writestr('release-manifest.json', json.dumps(manifest, indent=2))
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
        for name, digest in manifest.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest
    return {'path': str(output), 'runtime_files': len(files), 'sha256': hashlib.sha256(output.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New ZIP path, normally under .artifacts/deployment/.')
    parser.add_argument('--codebuild', action='store_true', help='Include only deploy/buildspec.yml as an additional build input.')
    parser.add_argument('--render', action='store_true', help='Include the free web-only Render blueprint.')
    args = parser.parse_args()
    print(json.dumps(package(ROOT, args.output.resolve(), include_codebuild=args.codebuild,
                             include_render=args.render), indent=2))


if __name__ == '__main__':
    main()
