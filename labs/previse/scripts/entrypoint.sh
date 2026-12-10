#!/bin/bash
set -euo pipefail

install -d -o mysql -g mysql -m 0755 /run/mysqld /var/lib/mysql
install -d -o www-data -g www-data -m 0755 /var/www
touch /var/www/file_access.log
chown www-data:www-data /var/www/file_access.log
chmod 0664 /var/www/file_access.log

if [ ! -d /var/lib/mysql/mysql ]; then
  mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi

mysqld --user=mysql --daemonize --pid-file=/run/mysqld/mysqld.pid --socket=/run/mysqld/mysqld.sock --bind-address=127.0.0.1
root_auth=unknown
for attempt in $(seq 1 60); do
  if mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -pprevise-training-db-2026 ping >/dev/null 2>&1; then
    root_auth=password
    break
  fi
  if mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping >/dev/null 2>&1; then
    root_auth=empty
    break
  fi
  sleep 1
done

if [ "$root_auth" = "empty" ]; then
  mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot <<'SQL'
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'previse-training-db-2026';
FLUSH PRIVILEGES;
SQL
elif [ "$root_auth" != "password" ]; then
  echo "MySQL did not become ready with either initial or configured root authentication." >&2
  exit 1
fi

cd /var/www/html
zip -qr /opt/previse/siteBackup.zip . -x 'siteBackup.zip'
php /opt/previse/scripts/init_db.php
ssh-keygen -A
mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -pprevise-training-db-2026 shutdown

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
