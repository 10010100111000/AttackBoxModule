#!/bin/sh
set -eu
for attempt in $(seq 1 60); do
  if mariadb-admin --protocol=tcp -h127.0.0.1 ping --silent >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
mariadb --protocol=tcp -h127.0.0.1 -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS strapi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'developer'@'127.0.0.1' IDENTIFIED BY '#J!:F9Zt2u';
CREATE USER IF NOT EXISTS 'developer'@'localhost' IDENTIFIED BY '#J!:F9Zt2u';
GRANT ALL PRIVILEGES ON strapi.* TO 'developer'@'127.0.0.1';
GRANT ALL PRIVILEGES ON strapi.* TO 'developer'@'localhost';
FLUSH PRIVILEGES;
SQL
