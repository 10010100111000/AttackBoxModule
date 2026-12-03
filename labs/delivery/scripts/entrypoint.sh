#!/bin/bash
set -euo pipefail

FLAG_DIR=/opt/delivery/flags
for name in web user root; do
    path="$FLAG_DIR/$name.txt"
    [[ -s "$path" ]] || { echo "[delivery] missing $name Flag seed" >&2; exit 1; }
    value="$(cat "$path")"
    [[ "$value" =~ ^TTP\{[a-z2-7]{16}\}$ ]] || { echo "[delivery] invalid $name Flag format" >&2; exit 1; }
done
[[ "$(cat "$FLAG_DIR/web.txt")" != "$(cat "$FLAG_DIR/user.txt")" ]]
[[ "$(cat "$FLAG_DIR/web.txt")" != "$(cat "$FLAG_DIR/root.txt")" ]]
[[ "$(cat "$FLAG_DIR/user.txt")" != "$(cat "$FLAG_DIR/root.txt")" ]]

install -d -o mysql -g mysql -m 0750 /var/lib/mysql /run/mysqld
install -d -o root -g root -m 0755 /run/sshd /run/php /var/log/supervisor /var/lib/delivery
rm -f /run/delivery-seeded
install -d -o maildeliverer -g maildeliverer -m 0750 /home/maildeliverer
install -d -o mattermost -g mattermost -m 0750 /opt/mattermost/data /opt/mattermost/logs /opt/mattermost/plugins /opt/mattermost/client/plugins
install -d -o www-data -g www-data -m 0750 /var/www/osticket/include

printf 'maildeliverer:%s\n' 'Youve_G0t_Mail!' | chpasswd
printf 'root:%s\n' 'PleaseSubscribe!21' | chpasswd
printf '%s\n' "$(cat "$FLAG_DIR/user.txt")" > /home/maildeliverer/user.txt
printf '%s\n' "$(cat "$FLAG_DIR/root.txt")" > /root/root.txt
chown maildeliverer:maildeliverer /home/maildeliverer/user.txt
chmod 0400 /home/maildeliverer/user.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt
chmod 0644 /opt/mattermost/config/config.json

if [[ ! -d /var/lib/mysql/mysql ]]; then
    mysql_install_db --user=mysql --datadir=/var/lib/mysql --skip-test-db
fi

ssh-keygen -A
# The ticket aliases are dynamic addresses, not UNIX users. Postfix validates
# them through local-recipient-regexp; the normal support/admin mailboxes
# remain real local aliases delivered to root's system mailbox.
touch /etc/aliases
grep -q '^admin:' /etc/aliases || printf '%s\n' 'admin: root' >> /etc/aliases
grep -q '^support:' /etc/aliases || printf '%s\n' 'support: root' >> /etc/aliases
newaliases

postfix check
if [[ ! -f /etc/postfix/transport-regexp ]]; then
    echo '/^[0-9]+@delivery\.trytopwn\.test$/ osticket:' > /etc/postfix/transport-regexp
fi

/usr/bin/supervisord -c /etc/supervisor/supervisord.conf &
SUPERVISOR_PID=$!
cleanup() {
    supervisorctl -c /etc/supervisor/supervisord.conf shutdown >/dev/null 2>&1 || true
    wait "$SUPERVISOR_PID" 2>/dev/null || true
}
trap cleanup EXIT

for i in $(seq 1 90); do
    if mysqladmin --protocol=socket -uroot ping --silent >/dev/null 2>&1; then break; fi
    if ! kill -0 "$SUPERVISOR_PID" 2>/dev/null; then echo "[delivery] supervisor exited during startup" >&2; exit 1; fi
    sleep 1
done
mysqladmin --protocol=socket -uroot ping --silent >/dev/null

mysql --protocol=socket -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS osticket CHARACTER SET utf8 COLLATE utf8_general_ci;
CREATE USER IF NOT EXISTS 'osticket'@'127.0.0.1' IDENTIFIED BY 'HelpdeskDb-2021';
ALTER USER 'osticket'@'127.0.0.1' IDENTIFIED BY 'HelpdeskDb-2021';
GRANT ALL PRIVILEGES ON osticket.* TO 'osticket'@'127.0.0.1';
CREATE USER IF NOT EXISTS 'osticket_router'@'127.0.0.1' IDENTIFIED BY 'TicketRouterReadOnly-2021';
ALTER USER 'osticket_router'@'127.0.0.1' IDENTIFIED BY 'TicketRouterReadOnly-2021';
GRANT SELECT ON osticket.* TO 'osticket_router'@'127.0.0.1';
CREATE DATABASE IF NOT EXISTS mattermost CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE USER IF NOT EXISTS 'mmuser'@'127.0.0.1' IDENTIFIED BY 'Crack_The_MM_Admin_PW';
ALTER USER 'mmuser'@'127.0.0.1' IDENTIFIED BY 'Crack_The_MM_Admin_PW';
GRANT ALL PRIVILEGES ON mattermost.* TO 'mmuser'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

cat > /etc/delivery-ticket-router.cnf <<'CNF'
[client]
host=127.0.0.1
user=osticket_router
password=TicketRouterReadOnly-2021
database=osticket
CNF
chown root:www-data /etc/delivery-ticket-router.cnf
chmod 0640 /etc/delivery-ticket-router.cnf

python3 /usr/local/bin/patch_osticket.py
if ! grep -q "OSTINSTALLED" /var/www/osticket/include/ost-config.php 2>/dev/null; then
    cp /var/www/osticket/include/ost-sampleconfig.php /var/www/osticket/include/ost-config.php
    chown www-data:www-data /var/www/osticket/include/ost-config.php
    chmod 0666 /var/www/osticket/include/ost-config.php
    COOKIE=/tmp/osticket-install.cookies
    HOST='helpdesk.delivery.trytopwn.test'
    curl -fsS -H "Host: $HOST" -c "$COOKIE" http://127.0.0.1/setup/install.php -o /tmp/osticket-prereq.html
    curl -fsS -H "Host: $HOST" -b "$COOKIE" -c "$COOKIE" -d 's=prereq' http://127.0.0.1/setup/install.php -o /tmp/osticket-config.html
    curl -fsS -H "Host: $HOST" -b "$COOKIE" -c "$COOKIE" -d 's=config' http://127.0.0.1/setup/install.php -o /tmp/osticket-install-form.html
    curl -fsS -H "Host: $HOST" -b "$COOKIE" -c "$COOKIE" -d 's=install' \
      --data-urlencode 'name=Delivery HelpDesk' \
      --data-urlencode 'email=support@delivery.trytopwn.test' \
      --data-urlencode 'lang_id=en_US' \
      --data-urlencode 'fname=Support' \
      --data-urlencode 'lname=Administrator' \
      --data-urlencode 'admin_email=admin@delivery.trytopwn.test' \
      --data-urlencode 'username=supportadmin' \
      --data-urlencode 'passwd=HelpdeskAdmin-2021' \
      --data-urlencode 'passwd2=HelpdeskAdmin-2021' \
      --data-urlencode 'prefix=ost_' \
      --data-urlencode 'dbhost=127.0.0.1' \
      --data-urlencode 'dbname=osticket' \
      --data-urlencode 'dbuser=osticket' \
      --data-urlencode 'dbpass=HelpdeskDb-2021' \
      http://127.0.0.1/setup/install.php -o /tmp/osticket-install-result.html
    grep -q "OSTINSTALLED" /var/www/osticket/include/ost-config.php || {
      tail -n 60 /var/log/nginx/helpdesk-error.log >&2 || true
      echo "[delivery] osTicket native installer did not complete" >&2
      exit 1
    }
    chown root:www-data /var/www/osticket/include/ost-config.php
    chmod 0640 /var/www/osticket/include/ost-config.php
    rm -rf /var/www/osticket/setup
    rm -f "$COOKIE" /tmp/osticket-*.html
fi

if ! mysql --protocol=socket -uroot mattermost -Nse "SELECT 1 FROM Users WHERE Username='root' LIMIT 1" | grep -q 1; then
    runuser -u mattermost -- /opt/mattermost/bin/mattermost --config=/opt/mattermost/config/config.json \
      user create --email root@delivery.trytopwn.test --username root --password 'PleaseSubscribe!21' --system_admin
fi
mysql --protocol=socket -uroot mattermost -e "UPDATE Users SET EmailVerified=1 WHERE Username='root';"
if ! mysql --protocol=socket -uroot mattermost -Nse "SELECT 1 FROM Teams WHERE Name='delivery' LIMIT 1" | grep -q 1; then
    runuser -u mattermost -- /opt/mattermost/bin/mattermost --config=/opt/mattermost/config/config.json \
      team create --name delivery --display_name 'Delivery' --email root@delivery.trytopwn.test
fi
# Mattermost 5.30 creates open teams with AllowOpenInvite=false by default.
# Explicitly enable open membership so a verified new user can discover and join
# the public Delivery team through the normal API, matching the intended workflow.
runuser -u mattermost -- /opt/mattermost/bin/mattermost --config=/opt/mattermost/config/config.json \
  team modify delivery --public
runuser -u mattermost -- /opt/mattermost/bin/mattermost --config=/opt/mattermost/config/config.json \
  channel rename delivery:town-square internal --display_name 'Internal' >/dev/null 2>&1 || true

supervisorctl -c /etc/supervisor/supervisord.conf start mattermost >/dev/null
for i in $(seq 1 120); do
    if curl -fsS http://127.0.0.1:8065/api/v4/system/ping >/dev/null 2>&1; then break; fi
    sleep 2
done
curl -fsS http://127.0.0.1:8065/api/v4/system/ping >/dev/null
MM_ROOT_PASSWORD='PleaseSubscribe!21' DELIVERY_WEB_FLAG="$FLAG_DIR/web.txt" python3 /usr/local/bin/delivery-seed-mattermost.py
printf 'ready\n' > /run/delivery-seeded
chmod 0644 /run/delivery-seeded
unset FLAG_DIR

wait "$SUPERVISOR_PID"
