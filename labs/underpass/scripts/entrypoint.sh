#!/bin/bash
set -euo pipefail
mkdir -p /run/mysqld /run/sshd /var/www/daloradius/var/log
chown mysql:mysql /run/mysqld
if [ ! -d /var/lib/mysql/mysql ]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql >/dev/null
fi
/usr/sbin/mariadbd --user=mysql --bind-address=127.0.0.1 &
db_pid=$!
for i in $(seq 1 60); do
  if mariadb-admin ping --silent >/dev/null 2>&1; then break; fi
  sleep 1
done
mariadb-admin ping --silent >/dev/null
if ! mariadb -Nse "SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME='raddb'" | grep -qx raddb; then
  mariadb -e "CREATE DATABASE raddb CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
  mariadb raddb < /opt/underpass/freeradius.sql
  mariadb raddb < /opt/underpass/daloradius.sql
  mariadb raddb <<'SQL'
INSERT INTO radcheck (username, attribute, op, value)
VALUES ('svcMosh', 'MD5-Password', ':=', '412DD4759978ACFCC81DEAB01B382403');
INSERT INTO userinfo (username, firstname, lastname, department, company)
VALUES ('svcMosh', 'Service', 'Mosh', 'Operations', 'Underpass');

-- Normal operator-managed accounts make the real RADIUS database look like
-- an ordinary deployment rather than a single-row clue. No OS users or SSH
-- passwords are created for these database-only subscriber entries.
INSERT INTO radcheck (username, attribute, op, value) VALUES
  ('maria.chen', 'MD5-Password', ':=', MD5('underpass-customer-01')),
  ('oliver.reed', 'MD5-Password', ':=', MD5('underpass-customer-02')),
  ('nina.patel', 'MD5-Password', ':=', MD5('underpass-customer-03')),
  ('ethan.brooks', 'MD5-Password', ':=', MD5('underpass-customer-04')),
  ('sophia.miller', 'MD5-Password', ':=', MD5('underpass-customer-05')),
  ('alex.turner', 'MD5-Password', ':=', MD5('underpass-customer-06')),
  ('lucas.wright', 'MD5-Password', ':=', MD5('underpass-customer-07')),
  ('isabella.hall', 'MD5-Password', ':=', MD5('underpass-customer-08'));
INSERT INTO userinfo (username, firstname, lastname, department, company) VALUES
  ('maria.chen', 'Maria', 'Chen', 'Customer Support', 'Underpass'),
  ('oliver.reed', 'Oliver', 'Reed', 'Operations', 'Underpass'),
  ('nina.patel', 'Nina', 'Patel', 'Finance', 'Underpass'),
  ('ethan.brooks', 'Ethan', 'Brooks', 'Facilities', 'Underpass'),
  ('sophia.miller', 'Sophia', 'Miller', 'Customer Support', 'Underpass'),
  ('alex.turner', 'Alex', 'Turner', 'Network Services', 'Underpass'),
  ('lucas.wright', 'Lucas', 'Wright', 'Engineering', 'Underpass'),
  ('isabella.hall', 'Isabella', 'Hall', 'Operations', 'Underpass');

CREATE USER IF NOT EXISTS 'raduser'@'localhost' IDENTIFIED BY 'radpass';
GRANT ALL PRIVILEGES ON raddb.* TO 'raduser'@'localhost';
FLUSH PRIVILEGES;
SQL
fi
/usr/sbin/snmpd -f -Lo &
snmp_pid=$!
/usr/sbin/sshd
/usr/sbin/apache2ctl -DFOREGROUND &
apache_pid=$!
trap 'kill "$apache_pid" "$snmp_pid" "$db_pid" 2>/dev/null || true' EXIT TERM INT
wait -n "$apache_pid" "$snmp_pid" "$db_pid"
exit 1
