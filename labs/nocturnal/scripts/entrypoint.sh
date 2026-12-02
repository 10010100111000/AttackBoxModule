#!/bin/bash
set -euo pipefail

start_mysql() {
    if [ -x /etc/init.d/mysql ]; then
        service mysql start
    elif [ -x /etc/init.d/mariadb ]; then
        service mariadb start
    else
        echo "No MariaDB init script found" >&2
        return 1
    fi
}


for flag in \
    /opt/nocturnal/flags/web-idor.txt \
    /var/www/nocturnal/flags/web-rce.txt \
    /home/tobias/user.txt \
    /root/root.txt
do
    test -s "$flag"
done

mkdir -p /run/sshd /var/run/apache2 /var/lock/apache2 /var/log/apache2
ssh-keygen -A
start_mysql

for attempt in $(seq 1 60); do
    if mysqladmin --protocol=socket -uroot -pNocturnalDbRoot-2026! ping --silent >/dev/null 2>&1; then
        break
    fi
    sleep 1
done
mysqladmin --protocol=socket -uroot -pNocturnalDbRoot-2026! ping --silent >/dev/null

/usr/local/bin/nocturnal-seed
service cron start
service php7.4-fpm start
service nginx start

/usr/sbin/sshd -D &
sshd_pid=$!
/usr/sbin/apachectl -D FOREGROUND &
apache_pid=$!

cleanup() {
    kill "$apache_pid" "$sshd_pid" 2>/dev/null || true
    service nginx stop >/dev/null 2>&1 || true
    service php7.4-fpm stop >/dev/null 2>&1 || true
    service cron stop >/dev/null 2>&1 || true
    if [ -x /etc/init.d/mysql ]; then service mysql stop; else service mariadb stop; fi >/dev/null 2>&1 || true
}
trap cleanup EXIT INT TERM

wait -n "$apache_pid" "$sshd_pid"
echo "Nocturnal: a required foreground service exited" >&2
exit 1
