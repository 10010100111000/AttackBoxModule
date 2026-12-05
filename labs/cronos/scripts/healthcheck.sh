#!/bin/sh
set -eu
curl -fsS --max-time 4 http://127.0.0.1/ >/dev/null
curl -fsS --max-time 6 -H 'Host: cronos.test' http://127.0.0.1/ | grep -q 'Cronos'
curl -fsS --max-time 4 -H 'Host: admin.cronos.test' http://127.0.0.1/ | grep -q 'UserName'
curl -fsS --max-time 4 -H 'Host: admin.cronos.test' http://127.0.0.1/ | grep -q 'Advertisement'
curl -fsS --max-time 4 -H 'Host: admin.cronos.test' http://127.0.0.1/style.css | grep -q 'ad-panel'
dig @127.0.0.1 cronos.test SOA +time=2 +tries=1 +short | grep -q 'ns1.cronos.test'
mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
nc -z -w 2 127.0.0.1 22
