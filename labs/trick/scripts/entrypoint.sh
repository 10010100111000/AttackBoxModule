#!/bin/bash
set -euo pipefail
umask 077

# Flags are baked into this image by the versioned CI release generator.
test -s /opt/trick/flags/database.txt
test -s /etc/nginx/audit/payroll-audit.txt
test -s /home/michael/user.txt
test -s /root/root.txt

# The target's reverse DNS record follows its actual per-instance address.
target_ip="${TRICK_TARGET_IPV4:-}"
if [[ -z "$target_ip" ]]; then
  target_ip="$(ip -4 -o addr show dev eth0 2>/dev/null | awk 'NR == 1 { sub(/\/.*/, "", $4); print $4 }')"
fi
target_ip="${target_ip:-192.0.2.10}"
if [[ ! "$target_ip" =~ ^([0-9]{1,3}\.){3}[0-9]{1,3}$ ]]; then
  echo "Trick: invalid target IPv4 address" >&2
  exit 1
fi
IFS=. read -r oct1 oct2 oct3 oct4 <<< "$target_ip"
sed -i "s/192\\.0\\.2\\.10/$target_ip/" /var/bind/trick.test.zone
cat > /var/bind/reverse.zone <<EOF
\$TTL 60
@ IN SOA trick.test. root.trick.test. (
  2026112901 60 60 3600 60
)
@ IN NS trick.test.
$oct4 IN PTR trick.test.
EOF
if ! grep -Fq "zone \"$oct3.$oct2.$oct1.in-addr.arpa\"" /etc/bind/named.conf; then
  cat >> /etc/bind/named.conf <<EOF

zone "$oct3.$oct2.$oct1.in-addr.arpa" {
    type master;
    file "/var/bind/reverse.zone";
    allow-transfer { any; };
};
EOF
fi
chown named:named /var/bind/reverse.zone
printf '%s\n' "$target_ip" > /run/trick-target-ip
chmod 0644 /run/trick-target-ip
named-checkconf /etc/bind/named.conf
named-checkzone trick.test /var/bind/trick.test.zone
named-checkzone "$oct3.$oct2.$oct1.in-addr.arpa" /var/bind/reverse.zone

# Preserve the per-instance account credential and SSH key across docker restart.
mkdir -p /home/michael/.ssh /run/mysqld /run/named /run/php-fpm /run/sshd /run/openrc /var/log /var/empty /var/lib/ttp
chmod 0700 /var/lib/ttp
chown root:root /var/lib/ttp
if [[ ! -s /var/lib/ttp/michael-password ]]; then
  openssl rand -hex 20 > /var/lib/ttp/michael-password
  chmod 0600 /var/lib/ttp/michael-password
fi
ssh_pass="$(cat /var/lib/ttp/michael-password)"
printf 'michael:%s\n' "$ssh_pass" | chpasswd
unset ssh_pass
chown -R michael:michael /home/michael
chmod 0700 /home/michael/.ssh
ssh-keygen -A
if [[ ! -s /home/michael/.ssh/id_rsa ]]; then
  ssh-keygen -q -t rsa -b 2048 -N '' -f /home/michael/.ssh/id_rsa
fi
if [[ ! -s /home/michael/.ssh/authorized_keys ]]; then
  ssh-keygen -y -f /home/michael/.ssh/id_rsa > /home/michael/.ssh/authorized_keys
fi
chown -R michael:michael /home/michael/.ssh
chmod 0700 /home/michael/.ssh
chmod 0600 /home/michael/.ssh/id_rsa /home/michael/.ssh/authorized_keys

chown mysql:mysql /run/mysqld /var/lib/mysql
if [[ ! -d /var/lib/mysql/mysql ]]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db >/dev/null
fi
mariadbd --user=mysql --datadir=/var/lib/mysql \
  --socket=/run/mysqld/mysqld.sock --pid-file=/run/mysqld/mysqld.pid \
  --bind-address=127.0.0.1 --skip-networking=0 --console &
db_pid=$!

for attempt in $(seq 1 75); do
  if mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$db_pid" 2>/dev/null; then
    echo "Trick: MariaDB exited during startup" >&2
    exit 1
  fi
  sleep 1
done
mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null

# Keep the DB password stable across restarts of this container.
db_pass_file=/var/lib/mysql/.ttp-db-pass
if [[ ! -s "$db_pass_file" ]]; then
  openssl rand -hex 24 > "$db_pass_file"
  chmod 0600 "$db_pass_file"
fi
db_pass="$(cat "$db_pass_file")"
database_flag="$(cat /opt/trick/flags/database.txt)"
mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot <<SQL
CREATE DATABASE IF NOT EXISTS payroll_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE payroll_db;
CREATE TABLE IF NOT EXISTS challenge_flags (flag_name VARCHAR(32) PRIMARY KEY, flag_value VARCHAR(64) NOT NULL);
INSERT IGNORE INTO challenge_flags (flag_name, flag_value) VALUES ('payroll', '$database_flag');
CREATE TABLE IF NOT EXISTS users (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  doctor_id INT NOT NULL DEFAULT 0,
  name VARCHAR(128) NOT NULL,
  type INT NOT NULL DEFAULT 1,
  address VARCHAR(255) NOT NULL DEFAULT '',
  contact VARCHAR(64) NOT NULL DEFAULT '',
  password VARCHAR(255) NOT NULL,
  username VARCHAR(64) NOT NULL
);
INSERT IGNORE INTO users (id, doctor_id, name, type, address, contact, password, username)
VALUES (1, 0, 'Administrator', 1, '', '', 'SuperGucciRainbowCake', 'Enemigosss');
CREATE TABLE IF NOT EXISTS department (id INT PRIMARY KEY, name VARCHAR(80) NOT NULL);
CREATE TABLE IF NOT EXISTS position (id INT PRIMARY KEY, name VARCHAR(80) NOT NULL, department_id INT NULL);
CREATE TABLE IF NOT EXISTS employee (id INT PRIMARY KEY, name VARCHAR(120) NOT NULL, department_id INT);
CREATE TABLE IF NOT EXISTS attendance (id INT PRIMARY KEY, employee_id INT, work_date DATE, datetime_log DATETIME NULL, log_type TINYINT NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS allowances (id INT PRIMARY KEY, name VARCHAR(80), amount DECIMAL(10,2));
CREATE TABLE IF NOT EXISTS deductions (id INT PRIMARY KEY, name VARCHAR(80), amount DECIMAL(10,2));
CREATE TABLE IF NOT EXISTS payroll (id INT PRIMARY KEY, employee_id INT, period VARCHAR(20), status VARCHAR(16) NOT NULL DEFAULT 'pending');
CREATE TABLE IF NOT EXISTS payroll_items (id INT PRIMARY KEY, payroll_id INT, amount DECIMAL(10,2));
CREATE TABLE IF NOT EXISTS employee_allowances (employee_id INT, allowance_id INT);
CREATE TABLE IF NOT EXISTS employee_deductions (employee_id INT, deduction_id INT);
ALTER TABLE employee MODIFY id INT NOT NULL AUTO_INCREMENT;
ALTER TABLE employee ADD COLUMN IF NOT EXISTS salary DECIMAL(10,2) NOT NULL DEFAULT 0;
ALTER TABLE position ADD COLUMN IF NOT EXISTS department_id INT NULL;
ALTER TABLE attendance ADD COLUMN IF NOT EXISTS datetime_log DATETIME NULL;
ALTER TABLE attendance ADD COLUMN IF NOT EXISTS log_type TINYINT NOT NULL DEFAULT 1;
ALTER TABLE payroll MODIFY id INT NOT NULL AUTO_INCREMENT;
ALTER TABLE payroll_items MODIFY id INT NOT NULL AUTO_INCREMENT;
INSERT IGNORE INTO department (id,name) VALUES (1,'Engineering'),(2,'Operations'),(3,'Finance');
INSERT IGNORE INTO position (id,name,department_id) VALUES (1,'Analyst',1),(2,'Administrator',2),(3,'Manager',3);
UPDATE position SET department_id = CASE id WHEN 1 THEN 1 WHEN 2 THEN 2 WHEN 3 THEN 3 ELSE department_id END WHERE department_id IS NULL;
INSERT IGNORE INTO employee (id,name,department_id,salary) VALUES
(1,'Avery Cole',1,62000),(2,'Jordan Blake',1,58000),(3,'Morgan Bell',2,54000),(4,'Riley Patel',3,68000),
(5,'Casey Wells',2,51000),(6,'Taylor Ross',1,59000),(7,'Rowan Hill',3,63000),(8,'Quinn Rivera',2,52000),
(9,'Harper Stone',1,61000),(10,'Drew Bennett',3,66000),(11,'Alexis Gray',2,55000),(12,'Jamie Ford',1,57000);
INSERT IGNORE INTO payroll (id,employee_id,period,status) VALUES
(1,1,'2022-11','approved'),(2,2,'2022-11','approved'),
(3,3,'2022-11','pending'),(4,4,'2022-11','approved'),
(5,5,'2022-11','pending'),(6,6,'2022-11','approved'),
(7,7,'2022-11','pending'),(8,8,'2022-11','approved'),
(9,9,'2022-11','approved'),(10,10,'2022-11','approved'),
(11,11,'2022-11','approved'),(12,12,'2022-11','approved');
INSERT IGNORE INTO payroll_items (id,payroll_id,amount) VALUES
(1,1,3900.00),(2,2,4100.00),(3,3,3250.00),(4,4,5400.00),
(5,5,3450.00),(6,6,4000.00),(7,7,4250.00),(8,8,3550.00),
(9,9,3900.00),(10,10,4650.00),(11,11,3300.00),(12,12,3950.00);
INSERT IGNORE INTO attendance (id,employee_id,work_date,datetime_log,log_type) VALUES
(1,1,'2022-11-14','2022-11-14 08:03:00',1),
(2,2,'2022-11-14','2022-11-14 08:06:00',1),
(3,3,'2022-11-14','2022-11-14 08:09:00',1),
(4,4,'2022-11-14','2022-11-14 08:12:00',1),
(5,5,'2022-11-14','2022-11-14 08:15:00',1),
(6,6,'2022-11-14','2022-11-14 08:18:00',1),
(7,7,'2022-11-14','2022-11-14 08:01:00',1),
(8,8,'2022-11-14','2022-11-14 08:04:00',1),
(9,9,'2022-11-14','2022-11-14 08:07:00',1),
(10,10,'2022-11-14','2022-11-14 08:10:00',1),
(11,11,'2022-11-14','2022-11-14 08:13:00',1),
(12,12,'2022-11-14','2022-11-14 08:16:00',1);
UPDATE attendance
SET datetime_log = CASE log_type
  WHEN 1 THEN DATE_ADD(TIMESTAMP(work_date, '08:00:00'), INTERVAL MOD(employee_id, 10) MINUTE)
  WHEN 2 THEN TIMESTAMP(work_date, '12:00:00')
  WHEN 3 THEN TIMESTAMP(work_date, '13:00:00')
  ELSE DATE_ADD(TIMESTAMP(work_date, '17:00:00'), INTERVAL MOD(employee_id, 10) MINUTE)
END
WHERE datetime_log IS NULL;
INSERT IGNORE INTO attendance (id,employee_id,work_date,datetime_log,log_type) VALUES
(13,1,'2022-11-14','2022-11-14 12:03:00',2),
(14,1,'2022-11-14','2022-11-14 13:03:00',3),
(15,1,'2022-11-14','2022-11-14 17:03:00',4),
(16,2,'2022-11-14','2022-11-14 12:06:00',2),
(17,2,'2022-11-14','2022-11-14 13:06:00',3),
(18,2,'2022-11-14','2022-11-14 17:06:00',4),
(19,3,'2022-11-14','2022-11-14 12:09:00',2),
(20,3,'2022-11-14','2022-11-14 13:09:00',3),
(21,3,'2022-11-14','2022-11-14 17:09:00',4),
(22,4,'2022-11-14','2022-11-14 12:12:00',2),
(23,4,'2022-11-14','2022-11-14 13:12:00',3),
(24,4,'2022-11-14','2022-11-14 17:12:00',4),
(25,5,'2022-11-14','2022-11-14 12:15:00',2),
(26,5,'2022-11-14','2022-11-14 13:15:00',3),
(27,5,'2022-11-14','2022-11-14 17:15:00',4),
(28,6,'2022-11-14','2022-11-14 12:18:00',2),
(29,6,'2022-11-14','2022-11-14 13:18:00',3),
(30,6,'2022-11-14','2022-11-14 17:18:00',4),
(31,7,'2022-11-14','2022-11-14 12:01:00',2),
(32,7,'2022-11-14','2022-11-14 13:01:00',3),
(33,7,'2022-11-14','2022-11-14 17:01:00',4),
(34,8,'2022-11-14','2022-11-14 12:04:00',2),
(35,8,'2022-11-14','2022-11-14 13:04:00',3),
(36,8,'2022-11-14','2022-11-14 17:04:00',4),
(37,9,'2022-11-14','2022-11-14 12:07:00',2),
(38,9,'2022-11-14','2022-11-14 13:07:00',3),
(39,9,'2022-11-14','2022-11-14 17:07:00',4),
(40,10,'2022-11-14','2022-11-14 12:10:00',2),
(41,10,'2022-11-14','2022-11-14 13:10:00',3),
(42,10,'2022-11-14','2022-11-14 17:10:00',4),
(43,11,'2022-11-14','2022-11-14 12:13:00',2),
(44,11,'2022-11-14','2022-11-14 13:13:00',3),
(45,11,'2022-11-14','2022-11-14 17:13:00',4),
(46,12,'2022-11-14','2022-11-14 12:16:00',2),
(47,12,'2022-11-14','2022-11-14 13:16:00',3),
(48,12,'2022-11-14','2022-11-14 17:16:00',4);
CREATE USER IF NOT EXISTS 'remo'@'127.0.0.1' IDENTIFIED BY '$db_pass';
ALTER USER 'remo'@'127.0.0.1' IDENTIFIED BY '$db_pass';
GRANT SELECT, INSERT, UPDATE, DELETE ON payroll_db.* TO 'remo'@'127.0.0.1';
GRANT FILE ON *.* TO 'remo'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
unset database_flag

cat > /var/www/payroll/db_connect.php <<EOF
<?php
mysqli_report(MYSQLI_REPORT_OFF);
\$conn = new mysqli('127.0.0.1', 'remo', '$db_pass', 'payroll_db');
if (\$conn->connect_errno) {
    http_response_code(503);
    exit('Service unavailable');
}
EOF
chown root:root /var/www/payroll/db_connect.php
chmod 0644 /var/www/payroll/db_connect.php
unset db_pass

# OpenSSH logs authentication failures to the local syslog socket.
touch /var/log/messages
printf 'rc_sys="docker"\n' > /etc/rc.conf
touch /run/openrc/softlevel
rc-service syslog-ng start

/usr/sbin/named -u named -g -c /etc/bind/named.conf &
named_pid=$!
php-fpm84 -F &
php_pid=$!
nginx -g 'daemon off;' &
nginx_pid=$!
/usr/sbin/sshd -D &
sshd_pid=$!

# Use the distribution's real OpenRC Fail2ban service.
rc-service fail2ban start

for attempt in $(seq 1 30); do
  if fail2ban-client ping >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
fail2ban-client ping >/dev/null
fail2ban-client status sshd >/dev/null

cleanup() {
  rc-service fail2ban stop >/dev/null 2>&1 || true
  rc-service syslog-ng stop >/dev/null 2>&1 || true
  for pid in "${sshd_pid:-}" "${nginx_pid:-}" "${php_pid:-}" "${named_pid:-}" "${db_pid:-}"; do
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; fi
  done
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait -n "$db_pid" "$named_pid" "$php_pid" "$nginx_pid" "$sshd_pid"
echo "Trick: a required service exited unexpectedly" >&2
exit 1
