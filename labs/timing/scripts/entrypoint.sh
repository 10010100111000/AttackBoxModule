#!/bin/bash
set -euo pipefail

install -d -o mysql -g mysql -m 0755 /run/mysqld /var/lib/mysql
install -d -o www-data -g www-data -m 0755 /var/www/html/images/uploads

if [ ! -d /var/lib/mysql/mysql ]; then
  mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi

mysqld --user=mysql --daemonize --pid-file=/run/mysqld/mysqld.pid --socket=/run/mysqld/mysqld.sock --bind-address=127.0.0.1
root_auth=unknown
for attempt in $(seq 1 60); do
  if mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -p4_V3Ry_l0000n9_p422w0rd -e 'SELECT 1' >/dev/null 2>&1; then
    root_auth=authenticated
    break
  fi
  if mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -e 'SELECT 1' >/dev/null 2>&1; then
    root_auth=empty
    break
  fi
  sleep 1
done

if [ "$root_auth" = "authenticated" ]; then
  mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -p4_V3Ry_l0000n9_p422w0rd <<'SQL'
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '4_V3Ry_l0000n9_p422w0rd';
FLUSH PRIVILEGES;
SQL
elif [ "$root_auth" = "empty" ]; then
  mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot <<'SQL'
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '4_V3Ry_l0000n9_p422w0rd';
FLUSH PRIVILEGES;
SQL
else
  echo "MySQL did not become ready with either initial or configured root authentication." >&2
  exit 1
fi

php /opt/timing/scripts/init_db.php

if [ ! -f /opt/source-files-backup.zip ]; then
  tmpdir=$(mktemp -d)
  mkdir -p "$tmpdir/backup"
  cp -r /var/www/html/. "$tmpdir/backup/"
  rm -rf "$tmpdir/backup/images/uploads"/*
  cd "$tmpdir/backup"
  git init -q
  git config user.name "grumpy"
  git config user.email "grumpy@localhost.com"
  cat > db_conn.php <<'PHP'
<?php
$pdo = new PDO('mysql:host=localhost;dbname=app', 'root', 'S3cr3t_unGu3ss4bl3_p422w0Rd');
PHP
  git add -A
  GIT_AUTHOR_DATE="2021-07-20T22:33:54+0000" GIT_COMMITTER_DATE="2021-07-20T22:33:54+0000" git commit -q -m "init"
  cat > db_conn.php <<'PHP'
<?php
$pdo = new PDO('mysql:host=localhost;dbname=app', 'root', '4_V3Ry_l0000n9_p422w0rd');
PHP
  git add db_conn.php
  GIT_AUTHOR_DATE="2021-07-20T22:34:13+0000" GIT_COMMITTER_DATE="2021-07-20T22:34:13+0000" git commit -q -m "db_conn updated"
  cd "$tmpdir"
  zip -qr /opt/source-files-backup.zip backup
  rm -rf "$tmpdir"
fi

ssh-keygen -A
mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -p4_V3Ry_l0000n9_p422w0rd shutdown

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
