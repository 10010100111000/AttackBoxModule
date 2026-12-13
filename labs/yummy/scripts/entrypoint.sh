#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/mysqld /run/sshd /run/caddy /var/log/mysql /data/scripts /data/web-exports
chown mysql:mysql /run/mysqld /var/log/mysql /data/web-exports
chmod 0777 /data/scripts
chmod 0700 /data/web-exports
setfacl -m u:www-data:--x /data/web-exports
setfacl -d -m u::rwx,u:www-data:r--,g::---,m::r--,o::--- /data/web-exports

if [ ! -d /var/lib/mysql/mysql ]; then
  mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi

install -o mysql -g mysql -m 0400 /usr/share/yummy-seed/mysql.txt /var/lib/mysql/mysql.txt

/usr/sbin/mysqld \
  --user=mysql \
  --datadir=/var/lib/mysql \
  --socket=/run/mysqld/mysqld.sock \
  --pid-file=/run/mysqld/mysqld.pid \
  --bind-address=127.0.0.1 \
  --secure-file-priv= \
  --log-error=/var/log/mysql/error.log &
mysql_pid=$!

mysql_ready=0
for attempt in $(seq 1 90); do
  if mysqladmin --socket=/run/mysqld/mysqld.sock --user=root ping --silent >/dev/null 2>&1; then
    mysql_ready=1
    break
  fi
  if ! kill -0 "$mysql_pid" 2>/dev/null; then
    echo "MySQL exited before becoming ready" >&2
    cat /var/log/mysql/error.log >&2 || true
    exit 1
  fi
  sleep 1
done
if [ "$mysql_ready" -ne 1 ]; then
  echo "MySQL did not become ready" >&2
  cat /var/log/mysql/error.log >&2 || true
  exit 1
fi

mysql --socket=/run/mysqld/mysqld.sock --user=root < /opt/app/sql/init.sql

ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e &
ssh_pid=$!

/usr/sbin/cron -f &
cron_pid=$!

runuser -u www-data -- /opt/venv/bin/gunicorn --chdir /opt/app --bind 127.0.0.1:3000 --workers 1 --threads 4 --access-logfile - --error-logfile - app:app &
app_pid=$!

/usr/bin/caddy run --config /etc/caddy/Caddyfile --adapter caddyfile &
caddy_pid=$!

cleanup() {
  kill "$caddy_pid" "$app_pid" "$cron_pid" "$ssh_pid" "$mysql_pid" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait -n "$caddy_pid" "$app_pid" "$cron_pid" "$ssh_pid" "$mysql_pid"
