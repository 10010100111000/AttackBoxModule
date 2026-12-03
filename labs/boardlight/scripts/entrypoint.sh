#!/usr/bin/env bash
set -Eeuo pipefail
umask 027

: "${DOLI_DB_PASSWORD:?DOLI_DB_PASSWORD required}"
: "${DOLI_ADMIN_PASSWORD:?DOLI_ADMIN_PASSWORD required}"

# The original Linux desktop exposes /dev/net; Docker's minimal /dev does not.
# Recreate the directory in the disposable target, without passing host devices.
install -d -o root -g root -m 0755 /dev/net
install -d -o mysql -g mysql -m 0755 /run/mysqld
install -d -o mysql -g mysql -m 0700 /var/lib/mysql
install -d -o www-data -g www-data -m 0750 /var/www/documents
install -d -o www-data -g www-data -m 0750 /var/lib/boardlight/contacts
if [[ ! -d /var/lib/mysql/mysql ]]; then
    mysql_install_db --user=mysql --datadir=/var/lib/mysql
fi

mysqld --user=mysql --bind-address=127.0.0.1 --socket=/run/mysqld/mysqld.sock &
db_pid=$!
web_pid=
ssh_pid=

cleanup() {
    trap - TERM INT EXIT
    if [[ -n "$web_pid" ]]; then kill -TERM "$web_pid" 2>/dev/null || true; fi
    if [[ -n "$ssh_pid" ]]; then kill -TERM "$ssh_pid" 2>/dev/null || true; fi
    timeout 8 mysqladmin -uroot --socket=/run/mysqld/mysqld.sock shutdown >/dev/null 2>&1 || kill -TERM "$db_pid" 2>/dev/null || true
    wait || true
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

ready=0
for i in $(seq 1 60); do
    if mysqladmin -uroot --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null 2>&1; then
        ready=1
        break
    fi
    kill -0 "$db_pid" 2>/dev/null || { echo "MariaDB stopped during startup" >&2; exit 1; }
    sleep 1
done
if [[ "$ready" != 1 ]]; then echo "MariaDB never became ready" >&2; exit 1; fi

mysql -uroot --socket=/run/mysqld/mysqld.sock <<SQL
CREATE DATABASE IF NOT EXISTS dolibarr CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'dolibarr'@'127.0.0.1' IDENTIFIED BY '${DOLI_DB_PASSWORD}';
ALTER USER 'dolibarr'@'127.0.0.1' IDENTIFIED BY '${DOLI_DB_PASSWORD}';
GRANT ALL PRIVILEGES ON dolibarr.* TO 'dolibarr'@'127.0.0.1';
SQL

# Real local user access and the vulnerable binary exist on the SAME target.
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
ssh_pid=$!
/usr/local/bin/docker-run.sh "$@" &
web_pid=$!

wait -n "$db_pid" "$ssh_pid" "$web_pid"
