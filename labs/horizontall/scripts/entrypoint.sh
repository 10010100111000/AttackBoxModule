#!/bin/sh
set -eu
mkdir -p /run/sshd /run/mysqld /var/log/supervisor
chown mysql:mysql /run/mysqld
ssh-keygen -A
if [ ! -d /var/lib/mysql/mysql ]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql >/dev/null
fi
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/horizontall.conf
