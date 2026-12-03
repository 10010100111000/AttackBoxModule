#!/usr/bin/env bash
set -euo pipefail

curl -fsS -H 'Host: hacknet.trytopwn.test' http://127.0.0.1/login >/dev/null
mariadb-admin --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" ping --silent >/dev/null
pgrep -u sandy -f 'gunicorn.*HackNet.wsgi' >/dev/null
pgrep -x sshd >/dev/null
bash -c ':</dev/tcp/127.0.0.1/22' 2>/dev/null
