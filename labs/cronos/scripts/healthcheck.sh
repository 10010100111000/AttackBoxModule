#!/bin/sh
set -eu
curl -fsS --max-time 4 http://127.0.0.1/ >/dev/null
landing=$(curl -fsS --max-time 6 -H 'Host: cronos.test' http://127.0.0.1/)
printf '%s' "$landing" | grep -q 'CRONOS'
printf '%s' "$landing" | grep -q 'laravel.com/docs'
printf '%s' "$landing" | grep -q 'laracasts.com'
printf '%s' "$landing" | grep -q 'laravel-news.com'
printf '%s' "$landing" | grep -q 'forge.laravel.com'
printf '%s' "$landing" | grep -q 'github.com/laravel'
curl -fsS --max-time 4 -H 'Host: admin.cronos.test' http://127.0.0.1/index.php >/dev/null
dig @127.0.0.1 cronos.test SOA +time=2 +tries=1 +short | grep -q 'ns1.cronos.test'
mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
nc -z -w 2 127.0.0.1 22
