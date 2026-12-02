#!/bin/bash
set -euo pipefail
for f in /etc/cronos/dns.flag /etc/cronos/sql.flag /home/noulis/user.txt /root/root.txt; do
  test -s "$f"
done
mkdir -p /run/mysqld /run/sshd
chown mysql:mysql /run/mysqld
if [ ! -d /var/lib/mysql/mysql ]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db > /dev/null
fi
/usr/sbin/mariadbd --user=mysql --datadir=/var/lib/mysql --socket=/run/mysqld/mysqld.sock --skip-networking &
mysql_pid=$!
for attempt in $(seq 1 70); do
  if mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null 2>&1; then break; fi
  if ! kill -0 "$mysql_pid" 2>/dev/null; then echo "MariaDB failed" >&2; exit 1; fi
  sleep 1
done
mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
# Flag values contain only safe base32 characters and are baked by CI.
sql_flag="$(tr -d '\r\n' </etc/cronos/sql.flag)"
mariadb --socket=/run/mysqld/mysqld.sock <<SQL
CREATE DATABASE IF NOT EXISTS admin;
CREATE USER IF NOT EXISTS 'cronos_app'@'localhost' IDENTIFIED BY 'cronos-Lab-DB-2026';
GRANT SELECT ON admin.* TO 'cronos_app'@'localhost';
USE admin;
CREATE TABLE IF NOT EXISTS users (id INT PRIMARY KEY, username VARCHAR(64), password CHAR(32));
INSERT IGNORE INTO users VALUES (1, 'admin', MD5('unavailable-login-password'));
CREATE TABLE IF NOT EXISTS notices (id INT PRIMARY KEY, message VARCHAR(128));
INSERT INTO notices (id, message) VALUES (1, '$sql_flag') ON DUPLICATE KEY UPDATE message=VALUES(message);
SQL
/usr/local/bin/cronos-setup-dns
/usr/sbin/named -g -u bind -c /etc/bind/named.conf &
dns_pid=$!
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
ssh_pid=$!
/usr/sbin/cron -f &
cron_pid=$!
/usr/sbin/apache2ctl -D FOREGROUND &
apache_pid=$!
cleanup() {
  kill "$apache_pid" "$cron_pid" "$ssh_pid" "$dns_pid" "$mysql_pid" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM
wait -n "$apache_pid" "$cron_pid" "$ssh_pid" "$dns_pid" "$mysql_pid"
