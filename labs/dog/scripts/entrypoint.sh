#!/bin/bash
set -euo pipefail
umask 077
mkdir -p /run/mysqld /run/sshd
chown mysql:mysql /run/mysqld
if [ ! -d /var/lib/mysql/mysql ]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db >/dev/null
fi
mariadbd --user=mysql --skip-networking --socket=/run/mysqld/mysqld.sock &
db_pid=$!
cleanup() {
    kill "${web_pid:-}" "${ssh_pid:-}" "${mailpit_pid:-}" "${cron_pid:-}" "$db_pid" 2>/dev/null || true
    wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM
for i in $(seq 1 60); do
    if mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null 2>&1; then break; fi
    kill -0 "$db_pid" || exit 1
    sleep 1
done
mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
cd /var/www/html
if [ ! -f /var/lib/mysql/.dog-initialized ]; then
    dbpass="$(cat /opt/dog/shared_password)"
    mariadb <<SQL
CREATE DATABASE IF NOT EXISTS dog_blog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'dog_blog'@'localhost' IDENTIFIED BY '$dbpass';
GRANT ALL PRIVILEGES ON dog_blog.* TO 'dog_blog'@'localhost';
SQL
    mkdir -p files
    chown www-data:www-data settings.php
    chmod 0600 settings.php
    chown -R www-data:www-data files modules themes layouts
    runuser -u www-data -- php core/scripts/install.sh --db-url="mysql://dog_blog:$dbpass@localhost/dog_blog" --account-name=tiffany --account-pass="$dbpass" --account-mail=tiffany@dog.test --site-mail=support@dog.test --site-name="Dog Blog"
    runuser -u www-data -- php /opt/dog/seed.php
    chown root:www-data settings.php
    chmod 0640 settings.php
    printf 'johncusack:%s\n' "$dbpass" | chpasswd
    touch /var/lib/mysql/.dog-initialized
fi
# Real local SMTP sink for Backdrop password resets. The UI remains on
# container loopback in normal runs; CI may bind it privately for business tests.
runuser -u mailpit -- env \
    MP_DATABASE=/var/lib/mailpit/mailpit.db \
    MP_SMTP_BIND_ADDR=127.0.0.1:1025 \
    MP_UI_BIND_ADDR="${DOG_MAIL_UI_BIND_ADDR:-127.0.0.1:8025}" \
    MP_WEBROOT=/ \
    /usr/local/bin/mailpit &
mailpit_pid=$!
for i in $(seq 1 30); do
    if curl -fsS http://127.0.0.1:8025/ >/dev/null 2>&1; then break; fi
    kill -0 "$mailpit_pid" || exit 1
    sleep 1
done
curl -fsS http://127.0.0.1:8025/ >/dev/null
cron -f &
cron_pid=$!
sleep 0.1
kill -0 "$cron_pid"
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
ssh_pid=$!
apache2ctl -D FOREGROUND &
web_pid=$!
wait -n "$web_pid" "$ssh_pid" "$db_pid"
