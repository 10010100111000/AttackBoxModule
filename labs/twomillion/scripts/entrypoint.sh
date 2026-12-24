#!/usr/bin/env bash
set -Eeuo pipefail

install -d -o mysql -g mysql -m 0755 /run/mysqld
install -d -o root -g root -m 0755 /run/sshd /run/php

if [[ ! -d /var/lib/mysql/mysql ]]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql >/dev/null
fi

/usr/sbin/mysqld \
    --user=mysql \
    --datadir=/var/lib/mysql \
    --socket=/run/mysqld/mysqld.sock \
    --pid-file=/run/mysqld/mysqld.pid \
    --bind-address=127.0.0.1 \
    --console &
DB_PID=$!

for attempt in $(seq 1 60); do
    if mysqladmin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null 2>&1; then
        break
    fi
    sleep 1
done

mysqladmin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot < /opt/twomillion/schema.sql

/usr/sbin/php-fpm8.1 --nodaemonize &
PHP_PID=$!

ssh-keygen -A
/usr/sbin/sshd -D -e &
SSH_PID=$!

nginx -g 'daemon off;' &
NGINX_PID=$!

cleanup() {
    kill "$NGINX_PID" "$SSH_PID" "$PHP_PID" "$DB_PID" 2>/dev/null || true
    wait 2>/dev/null || true
}
trap cleanup EXIT TERM INT

set +e
wait -n "$NGINX_PID" "$SSH_PID" "$PHP_PID" "$DB_PID"
status=$?
set -e
echo "TwoMillion service exited unexpectedly (status=$status)." >&2
exit "$status"
