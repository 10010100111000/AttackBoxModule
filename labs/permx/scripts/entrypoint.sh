#!/usr/bin/env bash
set -Eeuo pipefail
umask 027

install -d -o mysql -g mysql -m 0755 /run/mysqld
install -d -o mysql -g mysql -m 0700 /var/lib/mysql
install -d -o root -g root -m 0755 /run/sshd
install -d -o www-data -g www-data -m 0755 /run/apache2 /var/lock/apache2 /var/log/apache2
install -d -o www-data -g www-data -m 0775 /var/www/chamilo/main/inc/lib/javascript/bigupload/files
install -d -o www-data -g www-data -m 0775 /var/www/chamilo/var/tmp
install -d -o www-data -g www-data -m 0700 /var/www/.private
touch /var/log/php_errors.log
chown www-data:www-data /var/log/php_errors.log
chmod 0664 /var/log/php_errors.log

rm -f /run/mysqld/mysqld.sock /run/mysqld/mysqld.pid /run/mysqld/bootstrap.pid

if [[ ! -d /var/lib/mysql/mysql ]]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql >/dev/null
fi

db_pid=
cleanup_bootstrap() {
    if [[ -n "${db_pid}" ]] && kill -0 "${db_pid}" 2>/dev/null; then
        mysqladmin -uroot --protocol=socket --socket=/run/mysqld/mysqld.sock shutdown >/dev/null 2>&1 \
            || kill -TERM "${db_pid}" 2>/dev/null || true
        wait "${db_pid}" 2>/dev/null || true
    fi
}
trap cleanup_bootstrap EXIT

/usr/sbin/mariadbd \
    --user=mysql \
    --datadir=/var/lib/mysql \
    --console \
    --bind-address=127.0.0.1 \
    --socket=/run/mysqld/mysqld.sock \
    --pid-file=/run/mysqld/bootstrap.pid \
    --skip-log-bin &
db_pid=$!

ready=0
for attempt in $(seq 1 90); do
    if mysqladmin -uroot --protocol=socket --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null 2>&1; then
        ready=1
        break
    fi
    if ! kill -0 "${db_pid}" 2>/dev/null; then
        echo "MariaDB stopped during bootstrap" >&2
        wait "${db_pid}" || true
        exit 1
    fi
    sleep 1
done
if [[ "${ready}" != 1 ]]; then
    echo "MariaDB did not become ready during bootstrap" >&2
    exit 1
fi

php /opt/permx/scripts/init_db.php

mysqladmin -uroot --protocol=socket --socket=/run/mysqld/mysqld.sock shutdown >/dev/null
wait "${db_pid}"
db_pid=
trap - EXIT

ssh-keygen -A >/dev/null 2>&1
rm -f /run/mysqld/mysqld.sock /run/mysqld/mysqld.pid /run/mysqld/bootstrap.pid

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
