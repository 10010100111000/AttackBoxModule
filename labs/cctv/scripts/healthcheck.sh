#!/usr/bin/env bash
set -euo pipefail

mysqladmin --protocol=socket --socket=/var/run/mysqld/mysqld.sock -uroot ping >/dev/null
curl -fsS -H 'Host: cctv.ttp' http://127.0.0.1/ >/dev/null
curl -sS -o /dev/null -H 'Host: cctv.ttp' http://127.0.0.1/zm/
curl -fsS http://127.0.0.1:8765/ >/dev/null
for port in 22 1935 3306 33060 5000 7999 8554 8888 9081; do
  timeout 2 bash -c ">/dev/tcp/127.0.0.1/$port"
done
test -s /opt/video/backups/server.log
