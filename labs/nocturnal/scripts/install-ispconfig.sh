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

# The package's mod_php vhost can choose /var/www/ispconfig instead of the
# installed interface tree. Ensure both conditional DocumentRoots resolve to
# the real ISPConfig application (not Apache's otherwise-empty default root).
isp_vhost=/etc/apache2/sites-available/000-ispconfig.vhost
test -f "$isp_vhost"
test -f /usr/local/ispconfig/interface/web/login/index.php
sed -i 's#DocumentRoot /var/www/ispconfig/#DocumentRoot /usr/local/ispconfig/interface/web/#g' "$isp_vhost"
if grep -q 'DocumentRoot /var/www/ispconfig/' "$isp_vhost"; then
    echo "ISPConfig panel DocumentRoot did not update" >&2
    exit 1
fi

security_file=/usr/local/ispconfig/security/security_settings.ini
mkdir -p "$(dirname "$security_file")"
touch "$security_file"
if grep -q '^admin_allow_langedit=' "$security_file"; then
    sed -i 's/^admin_allow_langedit=.*/admin_allow_langedit=yes/' "$security_file"
else
    printf '\nadmin_allow_langedit=yes\n' >> "$security_file"
fi
chmod 0640 "$security_file"

# ISPConfig writes listeners into 000-ispconfig.vhost and 000-apps.vhost,
# not necessarily into ports.conf. Keep both control-panel ports on loopback.
for config in /etc/apache2/ports.conf /etc/apache2/sites-available/*.vhost; do
    [ -f "$config" ] || continue
    sed -i -E \
        -e 's/^[[:space:]]*Listen[[:space:]]+8080([[:space:]]*)$/Listen 127.0.0.1:8080/' \
        -e 's/^[[:space:]]*Listen[[:space:]]+8081([[:space:]]*)$/Listen 127.0.0.1:8081/' \
        "$config"
done
if grep -E '^[[:space:]]*Listen[[:space:]]+808[01]([[:space:]]|$)' \
    /etc/apache2/ports.conf /etc/apache2/sites-available/*.vhost; then
    echo "ISPConfig has an unbound wildcard listener" >&2
    exit 1
fi

service apache2 stop >/dev/null 2>&1 || true
if [ -x /etc/init.d/mysql ]; then service mysql stop >/dev/null 2>&1 || true; else service mariadb stop >/dev/null 2>&1 || true; fi
service cron stop >/dev/null 2>&1 || true
rm -rf /tmp/ispconfig3_install /tmp/ISPConfig-3.2.10p1.tar.gz /tmp/ispconfig-autoinstall.ini
