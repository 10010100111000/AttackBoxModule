#!/bin/sh
set -eu

# The TCP ping helper can report success even when authentication is denied.
# Wait for a real local socket query before creating the database principal.
ready=0
for attempt in $(seq 1 60); do
  if mariadb --protocol=socket -uroot -Nse 'SELECT 1' >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
test "$ready" -eq 1

mariadb --protocol=socket -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS strapi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'developer'@'127.0.0.1' IDENTIFIED BY '#J!:F9Zt2u';
CREATE USER IF NOT EXISTS 'developer'@'localhost' IDENTIFIED BY '#J!:F9Zt2u';
ALTER USER 'developer'@'127.0.0.1' IDENTIFIED BY '#J!:F9Zt2u';
ALTER USER 'developer'@'localhost' IDENTIFIED BY '#J!:F9Zt2u';
GRANT ALL PRIVILEGES ON strapi.* TO 'developer'@'127.0.0.1';
GRANT ALL PRIVILEGES ON strapi.* TO 'developer'@'localhost';
FLUSH PRIVILEGES;
SQL

ready=0
for attempt in $(seq 1 30); do
  if mariadb --protocol=tcp -h127.0.0.1 -udeveloper -p'#J!:F9Zt2u' strapi -Nse 'SELECT 1' >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
test "$ready" -eq 1
