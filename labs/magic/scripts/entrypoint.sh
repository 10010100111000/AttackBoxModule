#!/bin/bash
set -euo pipefail
mkdir -p /run/mysqld /run/sshd /var/log/mysql
chown mysql:mysql /run/mysqld
if [ ! -d /var/lib/mysql/mysql ]; then mysql_install_db --user=mysql --datadir=/var/lib/mysql >/dev/null; fi
/usr/sbin/mysqld --user=mysql --datadir=/var/lib/mysql --socket=/run/mysqld/mysqld.sock --pid-file=/run/mysqld/mysqld.pid --bind-address=127.0.0.1 --log-error=/var/log/mysql/error.log &
pid=$!
for i in $(seq 1 90); do
 if mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root ping --silent >/dev/null 2>&1; then break; fi
 kill -0 "$pid" 2>/dev/null || { cat /var/log/mysql/error.log; exit 1; }
 sleep 1
done
mysql --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root < /opt/magic/seed.sql
mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root shutdown
wait "$pid" || true
rm -f /usr/bin/mysql
ssh-keygen -A
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf