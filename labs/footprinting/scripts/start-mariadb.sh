#!/bin/bash
set -euo pipefail
mkdir -p /run/mysqld /var/lib/mysql
chown -R mysql:mysql /run/mysqld /var/lib/mysql
if [ ! -d /var/lib/mysql/mysql ]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db
fi
exec /usr/sbin/mariadbd --user=mysql --console --init-file=/opt/footprinting/mariadb-init.sql
