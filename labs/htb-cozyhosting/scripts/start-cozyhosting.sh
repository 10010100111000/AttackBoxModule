#!/usr/bin/env bash
set -euo pipefail

pg_ctlcluster 14 main start

runuser -u postgres -- psql -v ON_ERROR_STOP=1 \
  -c "ALTER USER postgres WITH PASSWORD 'Vg&nvzAQ7XxR';"

if ! runuser -u postgres -- psql -tAc \
  "SELECT 1 FROM pg_database WHERE datname='cozyhosting'" | grep -qx 1; then
  runuser -u postgres -- createdb cozyhosting
fi

PGPASSWORD='Vg&nvzAQ7XxR' psql -h 127.0.0.1 -U postgres -d cozyhosting \
  -v ON_ERROR_STOP=1 -f /opt/cozy/seed.sql

install -d -m 0755 /run/sshd
ssh-keygen -A
sshd -t
/usr/sbin/sshd
nginx

exec su -s /bin/bash -c 'exec java -jar /app/cloudhosting-0.0.1.jar' app
