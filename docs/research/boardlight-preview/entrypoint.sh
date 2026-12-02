#!/usr/bin/env bash
set -euo pipefail
umask 027
# Use unique hexadecimal credentials to avoid SQL and upstream configuration quoting issues.
for name in DOLI_DB_PASSWORD DOLI_ADMIN_PASSWORD DOLI_INSTANCE_UNIQUE_ID; do
  if [[ ! ${!name:-} =~ ^[a-fA-F0-9]{32,}$ ]]; then
    echo "Set $name to a unique hexadecimal value of at least 32 characters." >&2
    exit 1
  fi
done
install -d -o mysql -g mysql -m 0750 /run/mysqld /var/lib/mysql
if [[ ! -d /var/lib/mysql/mysql ]]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=socket
fi
mariadbd --user=mysql --bind-address=127.0.0.1 --socket=/run/mysqld/mysqld.sock &
db_pid=$!
web_pid=
cleanup() {
  if [[ -n "$web_pid" ]]; then kill -TERM "$web_pid" 2>/dev/null || true; fi
  mariadb-admin --socket=/run/mysqld/mysqld.sock shutdown 2>/dev/null || kill -TERM "$db_pid" 2>/dev/null || true
  wait || true
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
for ((i=0;i<60;i++)); do
  mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent && break
  kill -0 "$db_pid"
  sleep 1
done
mariadb --socket=/run/mysqld/mysqld.sock -uroot <<SQL
CREATE DATABASE IF NOT EXISTS dolibarr CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'dolibarr'@'127.0.0.1' IDENTIFIED BY '${DOLI_DB_PASSWORD}';
ALTER USER 'dolibarr'@'127.0.0.1' IDENTIFIED BY '${DOLI_DB_PASSWORD}';
GRANT ALL PRIVILEGES ON dolibarr.* TO 'dolibarr'@'127.0.0.1';
SQL
/usr/local/bin/docker-run.sh "$@" &
web_pid=$!
wait -n "$db_pid" "$web_pid"
