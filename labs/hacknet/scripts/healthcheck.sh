#!/usr/bin/env bash
set -euo pipefail

DB_ROOT_PASSWORD="$(cat /root/.hacknet-db-root-password)"
curl -fsS -H 'Host: hacknet.trytopwn.test' http://127.0.0.1/login >/dev/null
mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" -e 'SELECT 1' >/dev/null
pgrep -u sandy -f 'gunicorn.*HackNet.wsgi' >/dev/null
pgrep -x sshd >/dev/null
bash -c ':</dev/tcp/127.0.0.1/22' 2>/dev/null
