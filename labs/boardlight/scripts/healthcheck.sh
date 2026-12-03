#!/usr/bin/env bash
set -euo pipefail
test -f /var/www/documents/.boardlight-fixtures-v1
mysqladmin -uroot --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
pgrep -x sshd >/dev/null
curl -fsS --max-time 4 -H 'Host: boardlight.trytopwn.test' http://127.0.0.1/ | grep -q 'BoardLight'
curl -fsS --max-time 4 -H 'Host: crm.boardlight.trytopwn.test' http://127.0.0.1/ | grep -qi 'dolibarr'
