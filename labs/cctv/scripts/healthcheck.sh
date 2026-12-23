#!/usr/bin/env bash
set -euo pipefail

mysqladmin --protocol=socket --socket=/var/run/mysqld/mysqld.sock -uroot ping >/dev/null
curl -fsS -H 'Host: cctv.ttp' http://127.0.0.1/ >/dev/null
curl -fsS -H 'Host: cctv.ttp' http://127.0.0.1/zm/ >/dev/null
curl -fsS http://127.0.0.1:8765/ >/dev/null
curl -fsS http://127.0.0.1:7999/ >/dev/null
test -s /opt/video/backups/server.log
