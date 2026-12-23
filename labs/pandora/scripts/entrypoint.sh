#!/bin/sh
set -eu

mkdir -p /run/mysqld /run/sshd /var/log/pandora /etc/pandora
chown mysql:mysql /run/mysqld

if [ ! -d /var/lib/mysql/mysql ]; then
    mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi

mysqld_safe --user=mysql --datadir=/var/lib/mysql --bind-address=127.0.0.1 --skip-name-resolve >/var/log/pandora/mysqld.log 2>&1 &
MYSQL_PID=$!
ready=0
for attempt in $(seq 1 90); do
    if mysqladmin --protocol=socket -uroot ping --silent >/dev/null 2>&1; then
        ready=1
        break
    fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then
    cat /var/log/pandora/mysqld.log >&2 || true
    exit 1
fi

DB_PASSWORD_FILE=/etc/pandora/db-password
if [ ! -s "$DB_PASSWORD_FILE" ]; then
    openssl rand -hex 16 > "$DB_PASSWORD_FILE"
    chmod 0600 "$DB_PASSWORD_FILE"
fi
DB_PASSWORD=$(cat "$DB_PASSWORD_FILE")

if ! mysql --protocol=socket -uroot -Nse "SELECT 1 FROM information_schema.schemata WHERE schema_name='pandora'" | grep -q '^1$'; then
    mysql --protocol=socket -uroot <<SQL
CREATE DATABASE pandora CHARACTER SET utf8 COLLATE utf8_general_ci;
CREATE USER 'pandora'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON pandora.* TO 'pandora'@'localhost';
FLUSH PRIVILEGES;
SQL
    mysql --protocol=socket -uroot pandora < /opt/pandora-source/pandoradb.sql
    mysql --protocol=socket -uroot pandora < /opt/pandora-source/pandoradb_data.sql
    mysql --protocol=socket -uroot pandora < /opt/pandora-source/seed.sql
fi

if [ ! -s /var/www/pandora/pandora_console/include/config.php ]; then
    {
        printf '%s\n' '<?php'
        printf '%s\n' '$config["dbtype"] = "mysql";'
        printf '%s\n' '$config["mysqli"] = true;'
        printf '%s\n' '$config["dbname"] = "pandora";'
        printf '%s\n' '$config["dbuser"] = "pandora";'
        printf '%s\\n' "\\$config[\\\"dbpass\\\"] = \\\"${DB_PASSWORD}\\\";"
        printf '%s\n' '$config["dbhost"] = "localhost";'
        printf '%s\n' '$config["homedir"] = "/var/www/pandora/pandora_console";'
        printf '%s\n' '$config["homeurl"] = "http://pandora.panda.htb/pandora_console";'
        printf '%s\n' '$config["homeurl_static"] = "http://pandora.panda.htb/pandora_console";'
        printf '%s\n' '?>'
        cat /var/www/pandora/pandora_console/include/config.inc.php
    } > /var/www/pandora/pandora_console/include/config.php
    chown root:matt /var/www/pandora/pandora_console/include/config.php
    chmod 0640 /var/www/pandora/pandora_console/include/config.php
fi

if [ ! -s /etc/ssh/ssh_host_ed25519_key ]; then ssh-keygen -q -t ed25519 -N '' -f /etc/ssh/ssh_host_ed25519_key; fi
if [ ! -s /etc/ssh/ssh_host_rsa_key ]; then ssh-keygen -q -t rsa -b 3072 -N '' -f /etc/ssh/ssh_host_rsa_key; fi

DANIEL_PASSWORD=$(openssl rand -hex 12)
MATT_PASSWORD=$(openssl rand -hex 16)
printf 'daniel:%s\n' "$DANIEL_PASSWORD" | chpasswd
printf 'matt:%s\n' "$MATT_PASSWORD" | chpasswd
install -d -o matt -g matt -m 0700 /home/matt/.ssh

/usr/sbin/sshd
/usr/sbin/snmpd -f -Lo -C -c /etc/snmp/snmpd.conf >/var/log/pandora/snmpd.log 2>&1 &
/usr/local/bin/host_check -u daniel -p "$DANIEL_PASSWORD" >/var/log/pandora/host_check.log 2>&1 &

exec "$@"
