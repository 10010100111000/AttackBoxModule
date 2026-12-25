#!/bin/bash
set -euo pipefail

install -d -o mysql -g mysql /run/mysqld /var/lib/mysql
install -d -o www-data -g www-data /run/php

if [ ! -d /var/lib/mysql/mysql ]; then
    find /var/lib/mysql -mindepth 1 -maxdepth 1 -exec rm -rf {} +
    mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql --basedir=/usr
fi

/usr/sbin/mysqld \
    --user=mysql \
    --daemonize \
    --pid-file=/run/mysqld/mysqld.pid \
    --socket=/run/mysqld/mysqld.sock

cleanup_mysql() {
    mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock \
        --user=root shutdown >/dev/null 2>&1 || true
}
trap cleanup_mysql EXIT

ready=0
for attempt in $(seq 1 90); do
    if mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock \
        --user=root ping --silent >/dev/null 2>&1; then
        ready=1
        break
    fi
    sleep 1
done

if [ "$ready" -ne 1 ]; then
    echo "MySQL did not become ready" >&2
    exit 1
fi

cd /srv/altered
if [ ! -f .env ]; then
    cp .env.example .env
fi

if ! grep -q '^APP_KEY=base64:' .env; then
    php artisan key:generate --force
fi

php artisan config:clear
php artisan package:discover --ansi
php artisan config:cache

/usr/local/sbin/altered-setup

mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock \
    --user=root shutdown
trap - EXIT

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
