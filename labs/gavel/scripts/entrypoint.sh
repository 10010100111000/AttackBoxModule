#!/usr/bin/env bash
set -euo pipefail
mkdir -p /run/mysqld /run/sshd /var/run
chown mysql:mysql /run/mysqld
chmod 0755 /run/mysqld
if [ ! -d /var/lib/mysql/mysql ]; then
  mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi
mysqld_safe --datadir=/var/lib/mysql --bind-address=127.0.0.1 &
for attempt in $(seq 1 60); do mysqladmin ping --silent && break; sleep 1; done
mysqladmin ping --silent
mysql -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS gavel CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'gavel'@'localhost' IDENTIFIED BY 'gavel';
CREATE USER IF NOT EXISTS 'gavel'@'127.0.0.1' IDENTIFIED BY 'gavel';
GRANT ALL PRIVILEGES ON gavel.* TO 'gavel'@'localhost';
GRANT ALL PRIVILEGES ON gavel.* TO 'gavel'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
FLAG01="$(tr -d '\r\n' < /root/.gavel-seed/flag01.txt)"
FLAG02="$(tr -d '\r\n' < /root/.gavel-seed/web.txt)"
FLAG03="$(tr -d '\r\n' < /root/.gavel-seed/user.txt)"
FLAG04="$(tr -d '\r\n' < /root/.gavel-seed/root.txt)"
for value in "$FLAG01" "$FLAG02" "$FLAG03" "$FLAG04"; do [[ "$value" =~ ^TTP\{[a-z2-7]{16}\}$ ]] || { echo "Invalid Gavel Flag seed" >&2; exit 1; }; done
sed -e "s/__FLAG01__/$FLAG01/g" /opt/gavel/init.sql | mysql -uroot gavel
stat -c 'Gavel MySQL socket: %n %U:%G %a' /run/mysqld /run/mysqld/mysqld.sock
runuser -u www-data -- php -r 'new PDO("mysql:unix_socket=/run/mysqld/mysqld.sock;dbname=gavel;charset=utf8mb4", "gavel", "gavel"); echo "www-data PDO: connected\n";'
printf '%s\n' "$FLAG02" > /opt/gavel/flags/web.txt
printf '%s\n' "$FLAG03" > /home/auctioneer/user.txt
printf '%s\n' "$FLAG04" > /root/root.txt
chown root:www-data /opt/gavel/flags/web.txt; chmod 0640 /opt/gavel/flags/web.txt
chown root:auctioneer /home/auctioneer/user.txt; chmod 0640 /home/auctioneer/user.txt
chown root:root /root/root.txt; chmod 0400 /root/root.txt
chown root:root /opt/gavel /opt/gavel/.config /opt/gavel/.config/php /opt/gavel/.config/php/php.ini
chmod 0755 /opt/gavel /opt/gavel/.config /opt/gavel/.config/php
chmod 0644 /opt/gavel/.config/php/php.ini
chown root:root /opt/gavel/submission; chmod 0750 /opt/gavel/submission
/usr/sbin/sshd
/opt/gavel/gaveld &
GAVELD_PID=$!
php -r 'if (!extension_loaded("runkit7") || !function_exists("runkit_function_add") || !function_exists("runkit_function_remove")) exit(1); runkit_function_add("gavel_probe", "", "return 41 + 1;"); if (gavel_probe() !== 42) exit(1);'
echo "Gavel services ready (gaveld pid=$GAVELD_PID)"
exec apachectl -D FOREGROUND
