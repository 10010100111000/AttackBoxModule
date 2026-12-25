#!/bin/bash
set -euo pipefail

for attempt in $(seq 1 90); do
    if mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null 2>&1; then
        break
    fi
    sleep 1
done

mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null

mysql --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root <<'SQL'
CREATE DATABASE IF NOT EXISTS uhc
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'uhc'@'localhost'
  IDENTIFIED WITH mysql_native_password BY 'uhc-app-password';
ALTER USER 'uhc'@'localhost'
  IDENTIFIED WITH mysql_native_password BY 'uhc-app-password';
GRANT ALL PRIVILEGES ON uhc.* TO 'uhc'@'localhost';
GRANT FILE ON *.* TO 'uhc'@'localhost';
FLUSH PRIVILEGES;
SQL

cd /srv/altered
/usr/bin/php artisan migrate --force --seed
