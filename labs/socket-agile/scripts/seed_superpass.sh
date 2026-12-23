#!/bin/sh
set -eu

ready=0
attempt=0
while [ "$attempt" -lt 90 ]; do
    if mariadb-admin --socket=/run/mysqld/mysqld.sock -uroot ping >/dev/null 2>&1; then
        ready=1
        break
    fi
    attempt=$((attempt + 1))
    sleep 1
done

if [ "$ready" -ne 1 ]; then
    echo "MariaDB did not become ready" >&2
    exit 1
fi

mariadb --socket=/run/mysqld/mysqld.sock -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS superpass CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS superpasstest CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'superpassuser'@'127.0.0.1' IDENTIFIED BY 'dSA6l7q*yIVs$39Ml6ywvgK';
CREATE USER IF NOT EXISTS 'superpasstester'@'127.0.0.1' IDENTIFIED BY 'VUO8A2c2#3FnLq3*a9DX1U';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX ON superpass.* TO 'superpassuser'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX ON superpasstest.* TO 'superpasstester'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

/app/venv/bin/python /opt/socket-agile/scripts/seed_superpass.py
