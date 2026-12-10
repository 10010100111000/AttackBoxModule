#!/bin/bash
set -euo pipefail
curl -fsS http://127.0.0.1/login.php >/dev/null
mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -pprevise-training-db-2026 -e 'SELECT 1' >/dev/null
ss -lnt | grep -q ':22 '
