#!/usr/bin/env bash
set -Eeuo pipefail

mkdir -p /run/sshd /run/php /run/mysqld /var/lib/mysql
chown mysql:mysql /run/mysqld
chmod 0755 /run/sshd
ssh-keygen -A >/dev/null 2>&1

if [ ! -d /var/lib/mysql/mysql ]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db >/dev/null
fi

/usr/sbin/mariadbd --user=mysql --bind-address=127.0.0.1 --console &
db_pid=$!
apache_pid=""
fpm_pid=""
ssh_pid=""
redis_pid=""
node_pid=""

cleanup() {
    for pid in "$apache_pid" "$fpm_pid" "$ssh_pid" "$redis_pid" "$node_pid" "$db_pid"; do
        if [ -n "$pid" ]; then
            kill "$pid" 2>/dev/null || true
        fi
    done
    wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

for attempt in $(seq 1 90); do
    if mariadb-admin --protocol=socket -uroot ping --silent >/dev/null 2>&1; then break; fi
    sleep 1
done
mariadb-admin --protocol=socket -uroot ping --silent >/dev/null

if ! mariadb --protocol=socket -uroot -Nse "SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME='webapp'" | grep -qx webapp; then
    web_flag="$(tr -d '\r\n' < /opt/pollution/flags/web.txt)"
    [[ "$web_flag" =~ ^TTP\{[a-z2-7]{16}\}$ ]] || { echo "Invalid Web Flag seed" >&2; exit 1; }
    sed "s/__WEB_FLAG__/$web_flag/g" /opt/pollution/init.sql | mariadb --default-character-set=utf8mb4 --protocol=socket -uroot
fi

php /opt/pollution/seed_databases.php
install -o root -g victor -m 0640 /opt/pollution/flags/user.txt /home/victor/user.txt
install -o root -g root -m 0600 /opt/pollution/flags/root.txt /root/root.txt

/usr/bin/redis-server /etc/redis/redis.conf --daemonize no &
redis_pid=$!
for attempt in $(seq 1 30); do
    if REDISCLI_AUTH='COLLECTR3D1SPASS' redis-cli -h 127.0.0.1 ping 2>/dev/null | grep -qx PONG; then break; fi
    sleep 1
done
REDISCLI_AUTH='COLLECTR3D1SPASS' redis-cli -h 127.0.0.1 ping | grep -qx PONG

cd /home/victor/pollution_api
/usr/bin/node /root/pollution_api/index.js &
node_pid=$!

for attempt in $(seq 1 60); do
    if curl -fsS http://127.0.0.1:3000/health 2>/dev/null | grep -qx ok; then break; fi
    sleep 1
done
curl -fsS http://127.0.0.1:3000/health | grep -qx ok

/usr/local/sbin/php-fpm --nodaemonize &
fpm_pid=$!
/usr/sbin/sshd -D -e &
ssh_pid=$!
/usr/sbin/apache2ctl -D FOREGROUND &
apache_pid=$!

for attempt in $(seq 1 60); do
    if curl -fsS -H 'Host: collect.htb' http://127.0.0.1/health.php >/dev/null 2>&1; then break; fi
    sleep 1
done

if [ ! -f /var/lib/pollution/mybb-installed ]; then
    mariadb --protocol=socket -uroot -e "DROP DATABASE IF EXISTS forum; CREATE DATABASE forum CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    python3 /opt/pollution/install_mybb.py
    test -s /var/www/forum/inc/config.php
    test -s /var/www/forum/inc/settings.php
    touch /var/lib/pollution/mybb-installed
    rm -rf /var/www/forum/install
    chown root:www-data /var/www/forum/inc/config.php /var/www/forum/inc/settings.php
    chmod 0640 /var/www/forum/inc/config.php /var/www/forum/inc/settings.php
    chmod 0755 /var/www/forum/inc
    chown -R www-data:www-data /var/www/forum/uploads /var/www/forum/cache
fi
php -d display_errors=1 /opt/pollution/seed_forum.php || {
    echo "[pollution] MyBB seed failed; available forum tables:" >&2
    mariadb --protocol=socket -uroot -e "SHOW TABLES FROM forum" >&2 || true
    exit 1
}

echo "Pollution target services started"
set +e
wait -n "$apache_pid" "$fpm_pid" "$ssh_pid" "$redis_pid" "$node_pid" "$db_pid"
status=$?
set -e
exit "$status"
