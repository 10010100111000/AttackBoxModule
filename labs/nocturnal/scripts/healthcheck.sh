#!/bin/bash
set -euo pipefail

curl -fsS --max-time 4 http://127.0.0.1/health.php >/dev/null
mysqladmin --protocol=socket -uroot -pNocturnalDbRoot-2026! ping --silent >/dev/null
ss -ltn | grep -q '127.0.0.1:8080'
ss -ltn | grep -q ':22 '
ss -ltn | grep -q ':80 '
pgrep -x php-fpm7.4 >/dev/null
pgrep -x nginx >/dev/null
