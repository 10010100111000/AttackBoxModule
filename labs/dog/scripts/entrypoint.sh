#!/bin/sh
set -eu
umask 077
mkdir -p /run/mysqld
chown mysql:mysql /run/mysqld
if [ ! -d /var/lib/mysql/mysql ]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql >/dev/null
fi
mariadbd --user=mysql --skip-networking --socket=/run/mysqld/mysqld.sock &
db_pid=$!
trap 'kill "$db_pid" 2>/dev/null || true' EXIT
i=0
until mariadb-admin --socket=/run/mysqld/mysqld.sock ping --silent; do
    i=$((i+1))
    [ "$i" -lt 60 ] || exit 1
    sleep 1
done
cd /var/www/html
if [ ! -f /var/lib/mysql/.dog-initialized ]; then
    dbpass=$(openssl rand -hex 24)
    adminpass=${DOG_ADMIN_PASSWORD:-$(openssl rand -hex 24)}
    mariadb <<SQL
CREATE DATABASE IF NOT EXISTS dog_blog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'dog_blog'@'localhost' IDENTIFIED BY '$dbpass';
GRANT ALL PRIVILEGES ON dog_blog.* TO 'dog_blog'@'localhost';
SQL
    mkdir -p files
    chown www-data:www-data settings.php
    chmod 0600 settings.php
    chown -R www-data:www-data files
    su -s /bin/sh www-data -c 'php core/scripts/install.sh --db-url=mysql://dog_blog:'"$dbpass"'@localhost/dog_blog --account-name=editor --account-pass='"$(printf '%s' "$adminpass" | sed "s/'/'\\\\''/g")"' --account-mail=editor@example.invalid --site-mail=support@example.invalid --site-name="Dog Blog"'
    su -s /bin/sh www-data -c 'php /opt/dog/seed.php'
    chown root:www-data settings.php
    chmod 0640 settings.php
    touch /var/lib/mysql/.dog-initialized
fi
exec apache2ctl -D FOREGROUND
