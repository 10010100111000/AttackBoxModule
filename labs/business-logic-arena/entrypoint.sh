#!/bin/sh
set -eu
python /opt/arena/seed.py
exec gunicorn --workers 1 --worker-class gthread --threads 16 --timeout 60 --bind 0.0.0.0:8000 --access-logfile - wsgi:application
