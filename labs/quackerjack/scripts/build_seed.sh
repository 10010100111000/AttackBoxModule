#!/bin/bash
set -euo pipefail

mkdir -p /var/lib/mysql /var/log/mariadb
chown -R mysql:mysql /var/lib/mysql /var/log/mariadb
mysql_install_db --user=mysql --datadir=/var/lib/mysql >/tmp/quackerjack-mysql-install.log 2>&1

/usr/bin/mysqld_safe --user=mysql --datadir=/var/lib/mysql --bind-address=0.0.0.0 --log-error=/var/log/mariadb/mariadb.log &
MYSQL_SAFE_PID=$!

ready=0
for _ in $(seq 1 60); do
    if mysqladmin ping --silent >/dev/null 2>&1; then
        ready=1
        break
    fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then
    cat /var/log/mariadb/mariadb.log || true
    exit 1
fi

mysql -uroot -e "SET FOREIGN_KEY_CHECKS=0; SET FOREIGN_KEY_CHECKS=1;"
sed \
    -e 's/DATABASE_NAME/rconfig/g' \
    -e 's/SET FOREIGN_KEY_CHECKS=IF(@OLD_FOREIGN_KEY_CHECKS IS NULL, 1, @OLD_FOREIGN_KEY_CHECKS)/SET FOREIGN_KEY_CHECKS=1/' \
    /opt/quackerjack/rconfig.sql | mysql -uroot
mysql -uroot -e "CREATE USER 'rconfig'@'localhost' IDENTIFIED BY 'rConfig!2026'; GRANT ALL PRIVILEGES ON rconfig.* TO 'rconfig'@'localhost'; FLUSH PRIVILEGES;"
/opt/quackerjack/scripts/seed_flags.sh

mysqladmin -uroot shutdown
wait "$MYSQL_SAFE_PID" || true
rm -f /tmp/quackerjack-mysql-install.log /var/lib/mysql/*.pid /var/lib/mysql/*.sock
