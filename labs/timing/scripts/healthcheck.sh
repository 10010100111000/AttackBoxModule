#!/bin/bash
set -euo pipefail
curl -fsS http://127.0.0.1/login.php >/dev/null
mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -p4_V3Ry_l0000n9_p422w0rd -e 'SELECT 1' >/dev/null
ss -lnt | grep -q ':22 '
