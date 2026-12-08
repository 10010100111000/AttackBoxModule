#!/usr/bin/env bash
set -Eeuo pipefail
umask 027

: "${GUARDIAN_DOMAIN:?Set GUARDIAN_DOMAIN to a valid internal DNS suffix}"
GUARDIAN_DOMAIN="${GUARDIAN_DOMAIN,,}"
if [[ "$GUARDIAN_DOMAIN" != "trytopwn.test" ]]; then
  echo "Guardian: GUARDIAN_DOMAIN must be a valid internal DNS suffix" >&2
  exit 64
fi
export GUARDIAN_BASE_URL="http://portal.guardian.${GUARDIAN_DOMAIN}"
sed -i "s/@GUARDIAN_DOMAIN@/${GUARDIAN_DOMAIN}/g" \
  /etc/apache2/sites-available/guardian.conf \
  /home/gitea/gitea/custom/conf/app.ini
if grep -Fq '@GUARDIAN_DOMAIN@' /etc/apache2/sites-available/guardian.conf /home/gitea/gitea/custom/conf/app.ini; then
  echo "Guardian: unresolved domain placeholder" >&2
  exit 1
fi

mkdir -p /run/mysql /run/sshd /run/apache2 /var/lock/apache2 /var/log/mysql /var/lib/mysql-files
chown -R mysql:mysql /run/mysql /var/lib/mysql /var/log/mysql /var/lib/mysql-files
chown -R gitea:git /home/gitea
chown -R www-data:www-data /var/www/portal/attachment_uploads /var/lib/guardian
install -d -o root -g www-data -m 0750 /var/lib/guardian/flags
for host in "guardian.${GUARDIAN_DOMAIN}" "portal.guardian.${GUARDIAN_DOMAIN}" "gitea.guardian.${GUARDIAN_DOMAIN}"; do
  if ! grep -Fq " ${host}" /etc/hosts; then
    printf '127.0.0.1 %s\n' "$host" >> /etc/hosts
  fi
done
ssh-keygen -A
sshd -t

if pgrep -x mysqld >/dev/null; then
  echo "Guardian: a MySQL server process survived the previous lifecycle" >&2
  exit 1
fi
rm -f /run/mysql/guardian.sock /run/mysql/guardian.sock.lock /run/mysql/guardian.pid
if [ ! -d /var/lib/mysql/mysql ]; then
  /usr/local/mysql/bin/mysqld --defaults-file=/etc/mysql/guardian.cnf --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi
/usr/local/mysql/bin/mysqld --defaults-file=/etc/mysql/guardian.cnf --user=mysql &
mysql_pid=$!
for attempt in $(seq 1 120); do
  if mysqladmin --protocol=socket --socket=/run/mysql/guardian.sock -uroot ping --silent >/dev/null 2>&1; then break; fi
  if ! kill -0 "$mysql_pid" 2>/dev/null; then
    echo "Guardian: MySQL failed to start" >&2
    tail -n 80 /var/log/mysql/guardian.log 2>/dev/null || true
    exit 1
  fi
  sleep 1
done
mysqladmin --protocol=socket --socket=/run/mysql/guardian.sock -uroot ping --silent >/dev/null

if [ ! -f /var/lib/mysql/.guardian-initialized ]; then
  mysql --protocol=socket --socket=/run/mysql/guardian.sock -uroot <<'SQL'
ALTER USER 'root'@'localhost' IDENTIFIED BY 'Gu4rd14n_un1_1s_th3_b3st';
FLUSH PRIVILEGES;
SQL
  mysql --protocol=socket --socket=/run/mysql/guardian.sock -uroot -p'Gu4rd14n_un1_1s_th3_b3st' < /opt/guardian/schema.sql
  php /var/www/portal/scripts/seed.php
  touch /var/lib/mysql/.guardian-initialized
fi
mysql --protocol=socket --socket=/run/mysql/guardian.sock -uroot -p'Gu4rd14n_un1_1s_th3_b3st' -e 'ALTER TABLE guardiandb.users MODIFY user_id INT NOT NULL AUTO_INCREMENT'

if [ ! -f /home/gitea/data/gitea/gitea.db ]; then
  runuser -u gitea -- env HOME=/home/gitea USER=gitea GITEA_WORK_DIR=/home/gitea/gitea /usr/local/bin/gitea --config /home/gitea/gitea/custom/conf/app.ini migrate
fi
if ! runuser -u gitea -- env HOME=/home/gitea USER=gitea GITEA_WORK_DIR=/home/gitea/gitea /usr/local/bin/gitea --config /home/gitea/gitea/custom/conf/app.ini admin user list 2>/dev/null | grep -Fq 'jamil.enockson'; then
  runuser -u gitea -- env HOME=/home/gitea USER=gitea GITEA_WORK_DIR=/home/gitea/gitea /usr/local/bin/gitea --config /home/gitea/gitea/custom/conf/app.ini admin user create --username jamil.enockson --password DHsNnk3V503 --email jamil.enockson@guardian.${GUARDIAN_DOMAIN} --admin --must-change-password=false
fi
runuser -u gitea -- env HOME=/home/gitea USER=gitea GITEA_WORK_DIR=/home/gitea/gitea /usr/local/bin/gitea --config /home/gitea/gitea/custom/conf/app.ini web &
gitea_pid=$!
echo "[guardian] started Gitea pid=$gitea_pid" >&2
gitea_ready=0
for attempt in $(seq 1 90); do
  if curl -fsS http://127.0.0.1:3000/ >/dev/null 2>&1; then
    gitea_ready=1
    break
  fi
  if ! kill -0 "$gitea_pid" 2>/dev/null; then
    echo "Guardian: Gitea exited before opening its HTTP listener" >&2
    find /home/gitea/gitea/log -type f -maxdepth 2 -print -exec tail -n 80 {} \; 2>/dev/null || true
    exit 1
  fi
  sleep 1
done
if [ "$gitea_ready" -ne 1 ]; then
  echo "Guardian: Gitea did not become ready" >&2
  find /home/gitea/gitea/log -type f -maxdepth 2 -print -exec tail -n 80 {} \; 2>/dev/null || true
  exit 1
fi
python3 /opt/guardian/seed_gitea.py

install -o root -g www-data -m 0640 /opt/guardian/flags/lecturer.txt /var/lib/guardian/flags/lecturer.txt
install -o root -g www-data -m 0640 /opt/guardian/flags/admin.txt /var/lib/guardian/flags/admin.txt
install -o root -g www-data -m 0640 /opt/guardian/flags/web.txt /var/lib/guardian/flags/web.txt
install -o root -g jamil -m 0640 /opt/guardian/flags/user.txt /home/jamil/user.txt
install -o mark -g mark -m 0400 /opt/guardian/flags/mark.txt /home/mark/mark.txt
install -o root -g root -m 0600 /opt/guardian/flags/root.txt /root/root.txt

chown mark:admins /opt/scripts/utilities/utils/status.py
chmod 0770 /opt/scripts/utilities/utils/status.py
chown root:admins /opt/scripts/utilities/utils/db.py /opt/scripts/utilities/utils/attachments.py /opt/scripts/utilities/utils/logs.py /opt/scripts/utilities/utils/__init__.py
chmod 0640 /opt/scripts/utilities/utils/db.py /opt/scripts/utilities/utils/attachments.py /opt/scripts/utilities/utils/logs.py /opt/scripts/utilities/utils/__init__.py
chown root:admins /opt/scripts/utilities/utilities.py
chmod 0750 /opt/scripts/utilities/utilities.py
install -d -o mark -g mark -m 0700 /home/mark/.ssh
install -d -o mark -g mark -m 0775 /home/mark/confs
chown root:root /usr/local/bin/safeapache2ctl
chmod 0755 /usr/local/bin/safeapache2ctl
visudo -cf /etc/sudoers.d/guardian >/dev/null

/usr/sbin/sshd -D -e &
sshd_pid=$!
/usr/sbin/cron -f &
cron_pid=$!
su -s /bin/sh guardianbot -c 'PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright /opt/guardian-venv/bin/python /opt/guardian/bot/review.py' >/var/log/guardian-review.log 2>&1 &
bot_pid=$!
cleanup() {
  trap - EXIT INT TERM
  kill "$bot_pid" "$cron_pid" "$sshd_pid" "$gitea_pid" 2>/dev/null || true
  mysqladmin --connect-timeout=5 --protocol=socket --socket=/run/mysql/guardian.sock -uroot -p'Gu4rd14n_un1_1s_th3_b3st' shutdown >/dev/null 2>&1 || true
  for attempt in $(seq 1 15); do
    if ! kill -0 "$mysql_pid" 2>/dev/null; then break; fi
    sleep 1
  done
  if kill -0 "$mysql_pid" 2>/dev/null; then
    kill -TERM "$mysql_pid" 2>/dev/null || true
  fi
  for pid in "$bot_pid" "$cron_pid" "$sshd_pid" "$gitea_pid" "$mysql_pid"; do
    wait "$pid" 2>/dev/null || true
  done
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
/usr/sbin/apache2ctl -D FOREGROUND
