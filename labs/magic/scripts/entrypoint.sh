#!/bin/bash
set -euo pipefail
MYSQL_ROOT_PASSWORD='local-db-only'
MYSQL_SOCKET=/run/mysqld/mysqld.sock
mkdir -p /run/mysqld /run/sshd /var/log/mysql
chown mysql:mysql /run/mysqld
if [ ! -d /var/lib/mysql/mysql ]; then
    mysql_install_db --user=mysql --datadir=/var/lib/mysql >/dev/null
fi
/usr/sbin/mysqld --user=mysql --datadir=/var/lib/mysql --socket="$MYSQL_SOCKET" --pid-file=/run/mysqld/mysqld.pid --bind-address=127.0.0.1 --log-error=/var/log/mysql/error.log &
mysql_pid=$!
mysql_root() {
    MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql --protocol=socket --socket="$MYSQL_SOCKET" --user=root "$@" 2>/dev/null       || mysql --protocol=socket --socket="$MYSQL_SOCKET" --user=root "$@"
}
mysqladmin_root() {
    MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqladmin --protocol=socket --socket="$MYSQL_SOCKET" --user=root "$@" 2>/dev/null       || mysqladmin --protocol=socket --socket="$MYSQL_SOCKET" --user=root "$@"
}
ready=0
for attempt in $(seq 1 90); do
    if mysqladmin_root ping --silent >/dev/null 2>&1; then ready=1; break; fi
    if ! kill -0 "$mysql_pid" 2>/dev/null; then cat /var/log/mysql/error.log >&2; exit 1; fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then cat /var/log/mysql/error.log >&2; exit 1; fi
mysql_root < /opt/magic/seed.sql
mysqladmin_root shutdown
wait "$mysql_pid" || true
# The reference host exposed mysqldump but not the interactive mysql client.
rm -f /usr/bin/mysql
ssh-keygen -A
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
