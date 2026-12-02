"""Run the hosted web process after a read-only cloud preflight."""
import os
import sys

from .deployment import main as preflight


def main():
    status = preflight(['--check-database', '--require-existing-schema'])
    if status:
        return status
    # Replace this process so Gunicorn receives the host's shutdown signals.
    # Explicit arguments avoid shell quoting and environment expansion rules.
    command = [sys.executable, '-m', 'gunicorn', 'app:server', '--bind',
               '0.0.0.0:' + os.environ.get('PORT', '10000'),
               '--workers', '1', '--threads', '2', '--timeout', '120']
    sys.stdout.flush()
    sys.stderr.flush()
    os.execv(sys.executable, command)


if __name__ == '__main__':
    raise SystemExit(main())
