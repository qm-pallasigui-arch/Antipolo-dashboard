# Minimal container for the dashboard. Runs via gunicorn (production WSGI
# server), not the Dash/Flask dev server -- app.run()'s debug reloader and
# single-threaded dev server are not meant for anything but local development.

FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements-forecast.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy only runtime sources, never local accounts, uploads or deployment secrets.
COPY app.py ./
COPY dashboard/ ./dashboard/

ENV PORT=8050
ENV PROTOTYPE_MODE=true
ENV MPLCONFIGDIR=/tmp/antipolo-matplotlib
ENV PYTHONUNBUFFERED=1
EXPOSE 8050

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
	CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/healthz' % os.environ.get('PORT', '8050'))"

# `app:server` = the Flask WSGI app exposed in app.py (dashboard.app_instance.server).
# One worker bounds CPU use in the prototype AWS container: fitting is CPU-bound
# and browser session state does not require server-side worker affinity.
# The runtime supervises the web server and a separate serial forecast worker.
# Request threads serve navigation/polling; model fitting runs in a child process.
CMD ["python", "-m", "dashboard.monthly.runtime"]
