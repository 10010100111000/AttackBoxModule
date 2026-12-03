#!/bin/bash
set -euo pipefail
mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null
curl -fsS -H 'Host: health.test' http://127.0.0.1/ | grep -q 'HTTP Monitoring Tool'
curl -fsS http://127.0.0.1:3000/api/v1/users/search?q=susanne | grep -q susanne
kill -0 "$(cat /run/sshd.pid 2>/dev/null)" 2>/dev/null || pgrep -x sshd >/dev/null
