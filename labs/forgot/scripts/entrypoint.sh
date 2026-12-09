#!/bin/bash
set -euo pipefail

install -d -o mysql -g mysql -m 0755 /run/mysqld /var/lib/mysql
install -d -o root -g root -m 0755 /var/lib/forgot/sessions /var/log/varnish
if [ ! -s /etc/varnish/secret ]; then
  head -c 48 /dev/urandom | base64 > /etc/varnish/secret
fi
chmod 0600 /etc/varnish/secret
grep -q 'forgot.trytopwn.test' /etc/hosts || echo '127.0.0.1 forgot.trytopwn.test' >> /etc/hosts

if [ ! -f /var/lib/mysql/.forgot-initialized ]; then
  if [ ! -d /var/lib/mysql/mysql ]; then
    mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
  fi
  mysqld --user=mysql --daemonize --pid-file=/run/mysqld/mysqld.pid     --socket=/run/mysqld/mysqld.sock --bind-address=127.0.0.1
  for attempt in $(seq 1 60); do
    mysqladmin --socket=/run/mysqld/mysqld.sock ping >/dev/null 2>&1 && break
    sleep 1
  done
  mysql --protocol=socket --socket=/run/mysqld/mysqld.sock <<'SQL'
CREATE DATABASE IF NOT EXISTS app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'diego'@'localhost' IDENTIFIED BY 'dCb#1!x0%gjq';
CREATE USER IF NOT EXISTS 'diego'@'127.0.0.1' IDENTIFIED BY 'dCb#1!x0%gjq';
GRANT ALL PRIVILEGES ON app.* TO 'diego'@'localhost';
GRANT ALL PRIVILEGES ON app.* TO 'diego'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
  /opt/forgot/venv/bin/python /opt/forgot/app/init_db.py
  mysqladmin --socket=/run/mysqld/mysqld.sock shutdown
  touch /var/lib/mysql/.forgot-initialized
fi

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
