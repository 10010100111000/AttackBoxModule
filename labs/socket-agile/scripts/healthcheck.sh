#!/bin/bash
set -euo pipefail

curl -fsS -H 'Host: qreader.ttp' http://127.0.0.1/healthz >/dev/null
curl -fsS -H 'Host: superpass.ttp' http://127.0.0.1/healthz >/dev/null
curl -fsS -H 'Host: test.superpass.ttp' http://127.0.0.1:8080/healthz >/dev/null
mariadb-admin --socket=/run/mysqld/mysqld.sock -uroot ping >/dev/null 2>&1
timeout 2 bash -c ':</dev/tcp/127.0.0.1/22'
timeout 2 bash -c ':</dev/tcp/127.0.0.1/5789'
/usr/bin/sudo -V | grep -q '1.9.9'
