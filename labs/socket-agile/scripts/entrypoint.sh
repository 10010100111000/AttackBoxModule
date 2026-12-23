#!/bin/sh
set -eu

mkdir -p /run/sshd /run/mysqld /var/log/supervisor /var/log/socket-agile
chown mysql:mysql /run/mysqld /var/lib/mysql
ssh-keygen -A

if [ ! -d /var/lib/mysql/mysql ]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=normal --skip-test-db
fi

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
