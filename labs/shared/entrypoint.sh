#!/bin/bash
set -euo pipefail
mkdir -p /run/mysqld /run/php /run/sshd /run/redis
chown mysql:mysql /run/mysqld
ssh-keygen -A

if [ ! -d /var/lib/mysql/mysql ]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db >/dev/null
fi

/usr/sbin/mariadbd --user=mysql --bind-address=127.0.0.1 --console &
db_pid=$!
redis_pid=0
cron_pid=0
php_pid=0
ssh_pid=0
nginx_pid=0
cleanup() {
  kill "$nginx_pid" "$php_pid" "$ssh_pid" "$cron_pid" "$redis_pid" "$db_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

for attempt in $(seq 1 60); do
  if mariadb-admin --protocol=socket -uroot ping --silent >/dev/null 2>&1; then break; fi
  sleep 1
done
mariadb-admin --protocol=socket -uroot ping --silent >/dev/null

for flag_name in web user root; do
  flag_value="$(tr -d '\r\n' < "/opt/shared/flags/$flag_name.txt")"
  [[ "$flag_value" =~ ^TTP\{[a-z2-7]{16}\}$ || "$flag_value" =~ ^SHARED_[A-Z]+_PROBE_[0-9]+$ ]] || {
    echo "Invalid $flag_name Flag seed" >&2
    exit 1
  }
done

if ! mariadb --protocol=socket -uroot -Nse "SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME='checkout'" | grep -qx checkout; then
  web_flag="$(tr -d '\r\n' < /opt/shared/flags/web.txt)"
  [[ "$web_flag" =~ ^TTP\{[a-z2-7]{16}\}$ || "$web_flag" =~ ^SHARED_WEB_PROBE_[0-9]+$ ]] || { echo "Invalid Web flag seed" >&2; exit 1; }
  sed "s/__WEB_FLAG__/$web_flag/" /opt/shared/init.sql | mariadb --default-character-set=utf8mb4 --protocol=socket -uroot
fi

install -o dan_smith -g dan_smith -m 0400 /opt/shared/flags/user.txt /home/dan_smith/user.txt
install -o root -g root -m 0400 /opt/shared/flags/root.txt /root/root.txt
chmod 0755 /home/dan_smith

# Preserve the original observed Redis identity inside this isolated target
# container. This does not grant root access to the Docker host.
/usr/bin/redis-server /etc/redis/redis.conf --daemonize no &
redis_pid=$!
for attempt in $(seq 1 30); do
  if REDISCLI_AUTH='F2WHqJUz2WEz=Gqq' redis-cli -h 127.0.0.1 ping 2>/dev/null | grep -qx PONG; then break; fi
  sleep 1
done
REDISCLI_AUTH='F2WHqJUz2WEz=Gqq' redis-cli -h 127.0.0.1 ping | grep -qx PONG

/usr/sbin/cron -f &
cron_pid=$!
/usr/sbin/php-fpm7.4 --nodaemonize &
php_pid=$!
/usr/sbin/sshd -D -e &
ssh_pid=$!
/usr/sbin/nginx -g 'daemon off;' &
nginx_pid=$!

echo "Shared services started"
wait -n "$nginx_pid" "$php_pid" "$ssh_pid" "$cron_pid" "$redis_pid" "$db_pid"
echo "Shared: a required service exited" >&2
exit 1
