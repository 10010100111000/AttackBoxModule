#!/bin/sh
set -eu

curl --fail --silent --show-error --max-time 5 \
    http://127.0.0.1/login >/dev/null

mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock \
    --user=root ping --silent >/dev/null
