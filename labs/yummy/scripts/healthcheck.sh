#!/usr/bin/env bash
set -euo pipefail

curl -fsS -H 'Host: yummy.trytopwn.test' http://127.0.0.1/ | grep -qi 'Yummy'
mysqladmin --socket=/run/mysqld/mysqld.sock --user=root ping --silent >/dev/null
nc -z 127.0.0.1 22
