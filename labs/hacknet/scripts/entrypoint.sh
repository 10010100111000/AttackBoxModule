#!/usr/bin/env bash
set -euo pipefail

cd /var/www/HackNet
mkdir -p /run/sshd /run/mysqld /run/gunicorn /var/log/hacknet /var/tmp/django_cache
chown sandy:www-data /run/gunicorn
chmod 0770 /run/gunicorn
chown mysql:mysql /run/mysqld
chown sandy:www-data /var/tmp/django_cache
chmod 0777 /var/tmp/django_cache

/usr/sbin/mariadbd --user=mysql --datadir=/var/lib/mysql --socket=/run/mysqld/mysqld.sock \
    --pid-file=/run/mysqld/mysqld.pid --bind-address=127.0.0.1 --console \
    >>/var/log/hacknet/mariadb.log 2>&1 &
for _ in $(seq 1 60); do
    if mariadb-admin --protocol=socket -uroot ping --silent >/dev/null 2>&1; then
        break
    fi
    sleep 1
done
mariadb-admin --protocol=socket -uroot ping --silent >/dev/null

DB_AUTH=()
if [ -f /var/lib/mysql/.hacknet-initialized ]; then
    DB_AUTH=(-p"${DB_ROOT_PASSWORD}")
elif ! mariadb --protocol=socket -uroot -e 'SELECT 1' >/dev/null 2>&1; then
    DB_AUTH=(-p"${DB_ROOT_PASSWORD}")
fi
mariadb --protocol=socket -uroot "${DB_AUTH[@]}" -e 'SELECT 1' >/dev/null

if [ ! -f /var/lib/mysql/.hacknet-initialized ]; then
    mariadb --protocol=socket -uroot "${DB_AUTH[@]}" <<SQL
ALTER USER 'root'@'localhost' IDENTIFIED BY '${DB_ROOT_PASSWORD}';
CREATE DATABASE IF NOT EXISTS hacknet CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE USER IF NOT EXISTS 'sandy'@'localhost' IDENTIFIED BY 'h@ckn3tDBpa\$\$';
ALTER USER 'sandy'@'localhost' IDENTIFIED BY 'h@ckn3tDBpa\$\$';
GRANT ALL PRIVILEGES ON hacknet.* TO 'sandy'@'localhost';
FLUSH PRIVILEGES;
SQL
    touch /var/lib/mysql/.hacknet-initialized
fi

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" <<SQL
CREATE DATABASE IF NOT EXISTS hacknet CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE USER IF NOT EXISTS 'sandy'@'localhost' IDENTIFIED BY 'h@ckn3tDBpa\$\$';
GRANT ALL PRIVILEGES ON hacknet.* TO 'sandy'@'localhost';
FLUSH PRIVILEGES;
SQL

/opt/venv/bin/python manage.py migrate --noinput
/opt/venv/bin/python manage.py seed_demo

if [ ! -f /var/www/HackNet/backups/.archive-ready ]; then
    set -a
    . /root/.hacknet-secrets
    set +a
    /usr/local/bin/hacknet-setup-archives
    unset GPG_KEY_PASSPHRASE
fi

service cron start
ssh-keygen -A
/usr/sbin/sshd

su -s /bin/bash sandy -c 'cd /var/www/HackNet && exec /opt/venv/bin/gunicorn --workers 3 --access-logfile - --error-logfile - --bind unix:/run/gunicorn/gunicorn.sock --umask 007 HackNet.wsgi:application' \
    >>/var/log/hacknet/gunicorn.log 2>&1 &

ready=0
for _ in $(seq 1 60); do
    if curl --unix-socket /run/gunicorn/gunicorn.sock -fsS -H 'Host: hacknet.trytopwn.test' http://localhost/login >/dev/null; then
        ready=1
        break
    fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then
    cat /var/log/hacknet/gunicorn.log || true
    exit 1
fi

exec nginx -g 'daemon off;'
