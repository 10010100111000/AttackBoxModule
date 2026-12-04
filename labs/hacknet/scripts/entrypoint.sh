#!/usr/bin/env bash
set -euo pipefail

cd /var/www/HackNet
umask 077

mkdir -p /run/sshd /run/mysqld /run/gunicorn /var/log/hacknet /var/tmp/django_cache
chown sandy:www-data /run/gunicorn
chmod 0770 /run/gunicorn
chown mysql:mysql /run/mysqld
chown sandy:www-data /var/tmp/django_cache
chmod 0777 /var/tmp/django_cache

create_secret() {
    local path="$1"
    local bytes="$2"
    if [ ! -s "$path" ]; then
        openssl rand -hex "$bytes" > "$path"
        chmod 0600 "$path"
    fi
}

create_secret /root/.hacknet-db-root-password 24
create_secret /root/.hacknet-sandy-password 24

DB_ROOT_PASSWORD="$(cat /root/.hacknet-db-root-password)"
DB_PASSWORD='h@ckn3tDBpa$$'
if [ ! -s /root/.hacknet-root-password ]; then
    printf '%s\n' 'h4ck3rs4re3veRywh3re99' > /root/.hacknet-root-password
    chmod 0600 /root/.hacknet-root-password
fi
ROOT_LOGIN_PASSWORD="$(cat /root/.hacknet-root-password)"
SANDY_SSH_PASSWORD="$(cat /root/.hacknet-sandy-password)"

printf 'root:%s\n' "$ROOT_LOGIN_PASSWORD" | chpasswd
printf 'sandy:%s\n' "$SANDY_SSH_PASSWORD" | chpasswd

if [ ! -f /var/www/HackNet/backups/.archive-ready ] && [ ! -s /root/.hacknet-gpg-passphrase ]; then
    printf '%s\n' 'sweetheart' > /root/.hacknet-gpg-passphrase
    chmod 0600 /root/.hacknet-gpg-passphrase
fi

if [ ! -d /var/lib/mysql/mysql ]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=normal
fi

/usr/sbin/mariadbd --user=mysql --datadir=/var/lib/mysql --socket=/run/mysqld/mysqld.sock \
    --pid-file=/run/mysqld/mysqld.pid --bind-address=127.0.0.1 --console \
    >>/var/log/hacknet/mariadb.log 2>&1 &

DB_AUTH=()
if [ -f /var/lib/mysql/.hacknet-initialized ]; then
    DB_AUTH=(-p"$DB_ROOT_PASSWORD")
fi

ready=0
for _ in $(seq 1 60); do
    if mariadb --protocol=socket -uroot "${DB_AUTH[@]}" -e 'SELECT 1' >/dev/null 2>&1; then
        ready=1
        break
    fi
    if [ "${#DB_AUTH[@]}" -eq 0 ] && mariadb --protocol=socket -uroot -p"$DB_ROOT_PASSWORD" -e 'SELECT 1' >/dev/null 2>&1; then
        DB_AUTH=(-p"$DB_ROOT_PASSWORD")
        ready=1
        break
    fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then
    cat /var/log/hacknet/mariadb.log || true
    exit 1
fi

if [ ! -f /var/lib/mysql/.hacknet-initialized ]; then
    mariadb --protocol=socket -uroot "${DB_AUTH[@]}" <<SQL
ALTER USER 'root'@'localhost' IDENTIFIED BY '${DB_ROOT_PASSWORD}';
CREATE DATABASE IF NOT EXISTS hacknet CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE USER IF NOT EXISTS 'sandy'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
ALTER USER 'sandy'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON hacknet.* TO 'sandy'@'localhost';
FLUSH PRIVILEGES;
SQL
    touch /var/lib/mysql/.hacknet-initialized
    DB_AUTH=(-p"$DB_ROOT_PASSWORD")
fi

mariadb --protocol=socket -uroot "${DB_AUTH[@]}" <<SQL
CREATE DATABASE IF NOT EXISTS hacknet CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE USER IF NOT EXISTS 'sandy'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON hacknet.* TO 'sandy'@'localhost';
FLUSH PRIVILEGES;
SQL

/opt/venv/bin/python manage.py migrate --noinput
if [ ! -f /var/lib/mysql/.hacknet-community-seeded ]; then
    /opt/venv/bin/python manage.py seed_demo
    touch /var/lib/mysql/.hacknet-community-seeded
fi

if [ ! -f /var/lib/mysql/.hacknet-baseline-messages-seeded ]; then
    mariadb --protocol=socket -uroot "${DB_AUTH[@]}" hacknet < /usr/local/share/hacknet/archive/base-messages.sql
    touch /var/lib/mysql/.hacknet-baseline-messages-seeded
fi

if [ ! -f /var/www/HackNet/backups/.archive-ready ]; then
    /usr/local/bin/hacknet-setup-archives
fi

service cron start
ssh-keygen -A
/usr/sbin/sshd

su -s /bin/bash -g www-data sandy -c 'cd /var/www/HackNet && exec /opt/venv/bin/gunicorn --workers 3 --access-logfile - --error-logfile - --bind unix:/run/gunicorn/gunicorn.sock --umask 0022 HackNet.wsgi:application' \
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
chmod 0770 /run/gunicorn/gunicorn.sock

exec nginx -g 'daemon off;'
