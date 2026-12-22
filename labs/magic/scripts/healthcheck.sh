#!/bin/sh
set -eu
curl -fsS http://127.0.0.1/ >/dev/null
ss -lnt | grep -q ':22[[:space:]]'
mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root ping --silent >/dev/null 2>&1