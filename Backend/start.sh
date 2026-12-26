#!/usr/bin/env bash
set -e

celery -A app.celery worker --loglevel=info --pool=solo &
celery -A app.celery beat --loglevel=info &

exec gunicorn -w 2 -b "0.0.0.0:${PORT:-5000}" app:app
