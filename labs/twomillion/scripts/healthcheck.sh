#!/usr/bin/env bash
set -euo pipefail
curl --fail --silent --show-error \
    --resolve 2million.ttp:80:127.0.0.1 \
    http://2million.ttp/health.php | grep -qx 'ok'
mysqladmin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
test -s /run/mysqld/mysqld.pid
pgrep -x php-fpm8.1 >/dev/null
pgrep -x nginx >/dev/null
