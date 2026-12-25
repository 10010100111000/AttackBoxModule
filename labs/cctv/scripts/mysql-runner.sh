#!/usr/bin/env bash
set -euo pipefail

DATADIR=/var/lib/mysql
SOCKET=/var/run/mysqld/mysqld.sock
PIDFILE=/var/run/mysqld/mysqld.pid
mkdir -p /var/run/mysqld /var/lib/cctv
chown -R mysql:mysql /var/run/mysqld "$DATADIR"

if [ ! -d "$DATADIR/mysql" ]; then
  mysqld --initialize-insecure --user=mysql --datadir="$DATADIR"
fi

/usr/sbin/mysqld \
  --user=mysql \
  --datadir="$DATADIR" \
  --socket="$SOCKET" \
  --pid-file="$PIDFILE" \
  --bind-address=127.0.0.1 \
  --mysqlx=ON \
  --mysqlx-bind-address=127.0.0.1 \
  --console &
MYSQL_PID=$!

shutdown() {
  kill -TERM "$MYSQL_PID" 2>/dev/null || true
  wait "$MYSQL_PID" 2>/dev/null || true
}
trap shutdown TERM INT

ready=0
for _ in $(seq 1 90); do
  if mysqladmin --protocol=socket --socket="$SOCKET" -uroot ping >/dev/null 2>&1; then
    ready=1
    break
  fi
  if ! kill -0 "$MYSQL_PID" 2>/dev/null; then
    wait "$MYSQL_PID" || true
    exit 1
  fi
  sleep 1
done

if [ "$ready" != 1 ]; then
  echo "CCTV: MySQL did not become ready" >&2
  exit 1
fi

# ZoneMinder runs under www-data and connects through this local socket.
# Keep the socket private to the mysql group, which includes www-data.
chown mysql:mysql /var/run/mysqld "$SOCKET"
chmod 0770 /var/run/mysqld
chmod 0660 "$SOCKET"

if [ ! -f /var/lib/cctv/db-initialized ]; then
  mysql --protocol=socket --socket="$SOCKET" -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS zm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'zmuser'@'localhost' IDENTIFIED BY 'zmpass';
GRANT ALL PRIVILEGES ON zm.* TO 'zmuser'@'localhost';
FLUSH PRIVILEGES;
SQL
  mysql --protocol=socket --socket="$SOCKET" -uroot < /usr/share/zoneminder/db/zm_create.sql
  mysql --protocol=socket --socket="$SOCKET" -uroot < /opt/cctv/seed-zone-minder.sql
  touch /var/lib/cctv/db-initialized
fi

wait "$MYSQL_PID"
