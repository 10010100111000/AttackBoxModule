#!/usr/bin/env bash
set -euo pipefail

. /etc/outbound/seed.env

mkdir -p /run/mysqld /run/sshd /run/php /var/spool/postfix/private
chown mysql:mysql /run/mysqld
chown postfix:postfix /var/spool/postfix/private
ssh-keygen -A
/usr/sbin/sshd -t

if [ ! -d /var/lib/mysql/mysql ]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db
fi
chown -R mysql:mysql /var/lib/mysql

mariadbd --user=mysql --console --datadir=/var/lib/mysql \
  --socket=/run/mysqld/mysqld.sock --pid-file=/run/mysqld/mysqld.pid \
  --bind-address=127.0.0.1 --port=3306 --skip-log-error &
mariadb_pid=$!

ready=0
for _ in $(seq 1 90); do
  if mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
if [ "$ready" != "1" ]; then
  echo "MariaDB did not become ready" >&2
  exit 1
fi

mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS roundcube CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'roundcube'@'localhost' IDENTIFIED BY 'RCDBPass2025';
GRANT ALL PRIVILEGES ON roundcube.* TO 'roundcube'@'localhost';
FLUSH PRIVILEGES;
SQL

if ! mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -N roundcube -e "SHOW TABLES LIKE 'session'" | grep -qx session; then
  mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot roundcube < /var/www/roundcube/SQL/mysql.initial.sql
fi

# Start real IMAP before Postfix so its SASL socket is available.
dovecot -F &
dovecot_pid=$!
ready=0
for _ in $(seq 1 30); do
  if nc -z 127.0.0.1 143 && test -S /var/spool/postfix/private/auth; then
    ready=1
    break
  fi
  sleep 1
done
if [ "$ready" != "1" ]; then
  echo "Dovecot IMAP/auth socket did not become ready" >&2
  exit 1
fi

postfix start-fg &
postfix_pid=$!
ready=0
for _ in $(seq 1 30); do
  if nc -z 127.0.0.1 25 && nc -z 127.0.0.1 587; then
    ready=1
    break
  fi
  sleep 1
done
if [ "$ready" != "1" ]; then
  echo "Postfix SMTP did not become ready" >&2
  exit 1
fi

if [ ! -f /var/lib/mysql/.outbound-mail-seeded ]; then
  mail_flag="$(cat /opt/outbound/flags/mail.txt)"
  sed "1a Date: $(date -R)" /opt/outbound/mail/log-access-approval.eml | /usr/sbin/sendmail -i -f mel@outbound.test -t
  sed -e "s|__JACOB_SSH_PASSWORD__|$OUTBOUND_JACOB_SSH_PASSWORD|g" -e "1a Date: $(date -R)" /opt/outbound/mail/ssh-credential-rotation.eml | /usr/sbin/sendmail -i -f mel@outbound.test -t
  sed -e "s|__MAIL_FLAG__|$mail_flag|g" -e "1a Date: $(date -R)" /opt/outbound/mail/mailbox-migration-receipt.eml | /usr/sbin/sendmail -i -f mailroom@outbound.test -t
  unset mail_flag
  for _ in $(seq 1 30); do
    count="$(find /home/jacob/Maildir/new -maxdepth 1 -type f | wc -l)"
    [ "$count" -ge 3 ] && break
    sleep 1
  done
  count="$(find /home/jacob/Maildir/new -maxdepth 1 -type f | wc -l)"
  [ "$count" -ge 3 ] || { echo "Postfix did not deliver all seeded Jacob messages" >&2; exit 1; }
  touch /var/lib/mysql/.outbound-mail-seeded
fi

# These credentials have served their provisioning purpose; never pass them to service processes.
unset OUTBOUND_TYLER_MAIL_PASSWORD OUTBOUND_JACOB_MAIL_PASSWORD OUTBOUND_JACOB_SSH_PASSWORD

# Start PHP-FPM and wait for its configured Unix socket before exposing Nginx.
php-fpm8.3 -F --force-stderr &
php_fpm_pid=$!
ready=0
for _ in $(seq 1 30); do
  if nc -z 127.0.0.1 9000; then
    ready=1
    break
  fi
  if ! kill -0 "$php_fpm_pid" 2>/dev/null; then
    echo "PHP-FPM exited during startup" >&2
    cat /var/log/php8.3-fpm.log >&2 2>/dev/null || true
    exit 1
  fi
  sleep 1
done
if [ "$ready" != "1" ]; then
  echo "PHP-FPM listener 127.0.0.1:9000 did not become ready" >&2
  ps -ef >&2 || true
  cat /var/log/php8.3-fpm.log >&2 2>/dev/null || true
  exit 1
fi

nginx -g 'daemon off;' &
nginx_pid=$!
/usr/sbin/sshd -D -e &
sshd_pid=$!

ready=0
for _ in $(seq 1 60); do
  if curl --max-time 5 -fsS -H 'Host: mail.outbound.test' http://127.0.0.1/ -o /tmp/outbound-http-body 2>/tmp/outbound-http-error     && grep -q 'rcversion' /tmp/outbound-http-body; then
    ready=1
    break
  fi
  sleep 1
done
if [ "$ready" != "1" ]; then
  echo "Roundcube Webmail did not become ready" >&2
  cat /tmp/outbound-http-error >&2 2>/dev/null || true
  cat /var/log/nginx/error.log >&2 2>/dev/null || true
  cat /var/log/php8.3-fpm.log >&2 2>/dev/null || true
  ps -ef >&2 || true
  ls -la /run/php >&2 || true
  exit 1
fi
nc -z 127.0.0.1 22

/usr/local/bin/outbound-seed-jacob-session

web_flag="$(cat /opt/outbound/flags/web.txt)"
mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot roundcube <<SQL
INSERT INTO identities
  (user_id, changed, del, standard, name, organization, email, signature, html_signature)
SELECT u.user_id, NOW(), 0, 1, 'Jacob', 'Outbound Support', 'jacob@outbound.test',
       'Outbound support signature.', 0
FROM users u
WHERE u.username = 'jacob'
  AND NOT EXISTS (
    SELECT 1 FROM identities i WHERE i.user_id = u.user_id AND i.standard = 1 AND i.del = 0
  );
UPDATE identities i
JOIN users u ON u.user_id = i.user_id
SET i.signature = CONCAT('Outbound support signature. Ticket reference: ', '$web_flag')
WHERE u.username = 'jacob' AND i.standard = 1 AND i.del = 0;
SQL
unset web_flag

trap 'kill "$mariadb_pid" "$dovecot_pid" "$postfix_pid" "$php_fpm_pid" "$nginx_pid" "$sshd_pid" 2>/dev/null || true' EXIT
wait -n "$mariadb_pid" "$dovecot_pid" "$postfix_pid" "$php_fpm_pid" "$nginx_pid" "$sshd_pid"
