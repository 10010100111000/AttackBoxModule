#!/bin/bash
set -euo pipefail

# Docker build does not permit changing UTS hostname; autoinstall.ini sets FQDN.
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

start_mysql
service cron start
service apache2 start

for attempt in $(seq 1 60); do
    if mysqladmin --protocol=socket -uroot ping --silent >/dev/null 2>&1; then
        break
    fi
    sleep 1
done
mysqladmin --protocol=socket -uroot ping --silent >/dev/null

mysql --protocol=socket -uroot <<'SQL'
ALTER USER 'root'@'localhost' IDENTIFIED BY 'NocturnalDbRoot-2026!';
FLUSH PRIVILEGES;
SQL

curl -fsSL --retry 4 https://www.ispconfig.org/downloads/ISPConfig-3.2.10p1.tar.gz -o /tmp/ISPConfig-3.2.10p1.tar.gz
tar -xzf /tmp/ISPConfig-3.2.10p1.tar.gz -C /tmp
test -f /tmp/ispconfig3_install/install/install.php

cd /tmp/ispconfig3_install/install
php -q install.php --autoinstall=/tmp/ispconfig-autoinstall.ini

security_file=/usr/local/ispconfig/security/security_settings.ini
mkdir -p "$(dirname "$security_file")"
touch "$security_file"
if grep -q '^admin_allow_langedit=' "$security_file"; then
    sed -i 's/^admin_allow_langedit=.*/admin_allow_langedit=yes/' "$security_file"
else
    printf '\nadmin_allow_langedit=yes\n' >> "$security_file"
fi
chmod 0640 "$security_file"

if grep -q '^Listen 8080$' /etc/apache2/ports.conf; then
    sed -i 's/^Listen 8080$/Listen 127.0.0.1:8080/' /etc/apache2/ports.conf
fi

service apache2 stop >/dev/null 2>&1 || true
if [ -x /etc/init.d/mysql ]; then service mysql stop >/dev/null 2>&1 || true; else service mariadb stop >/dev/null 2>&1 || true; fi
service cron stop >/dev/null 2>&1 || true
rm -rf /tmp/ispconfig3_install /tmp/ISPConfig-3.2.10p1.tar.gz /tmp/ispconfig-autoinstall.ini
