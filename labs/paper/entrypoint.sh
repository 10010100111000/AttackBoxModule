#!/usr/bin/env bash
set -Eeuo pipefail

MYSQL_PID=''
PHPFPM_PID=''
DBUS_PID=''
ROCKETCHAT_PID=''
HUBOT_PID=''
SSHD_PID=''
HTTPD_PID=''

log() {
  printf '[paper] %s\n' "$*"
}

cleanup() {
  for pid in "$HTTPD_PID" "$SSHD_PID" "$PHPFPM_PID" "$HUBOT_PID" "$ROCKETCHAT_PID" "$DBUS_PID" "$MYSQL_PID"; do
    if [ -n "$pid" ]; then
      kill "$pid" 2>/dev/null || true
    fi
  done
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

mkdir -p /run/dbus /run/sshd /var/lib/mysql /var/lib/mongodb /var/log/mongodb /var/lib/paper
chown dbus:dbus /run/dbus
chown mysql:mysql /var/lib/mysql
chown mongod:mongod /var/lib/mongodb /var/log/mongodb

if [ ! -d /var/lib/mysql/mysql ]; then
  log 'initializing MariaDB'
  mysql_install_db --user=mysql --datadir=/var/lib/mysql >/var/log/mysql-install.log 2>&1
fi

log 'starting MariaDB'
/usr/bin/mysqld_safe --datadir=/var/lib/mysql --user=mysql --bind-address=127.0.0.1 \
  >/var/log/mariadb.log 2>&1 &
MYSQL_PID=$!

for attempt in $(seq 1 90); do
  if mysqladmin --protocol=socket -uroot ping --silent >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
mysqladmin --protocol=socket -uroot ping --silent >/dev/null

mysql -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS wordpress CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'wpuser'@'127.0.0.1' IDENTIFIED BY 'WPdb_52_3!';
CREATE USER IF NOT EXISTS 'wpuser'@'localhost' IDENTIFIED BY 'WPdb_52_3!';
GRANT ALL PRIVILEGES ON wordpress.* TO 'wpuser'@'127.0.0.1';
GRANT ALL PRIVILEGES ON wordpress.* TO 'wpuser'@'localhost';
FLUSH PRIVILEGES;
SQL

cat > /var/www/office.paper/wp-config.php <<'PHP'
<?php
define('DB_NAME', 'wordpress');
define('DB_USER', 'wpuser');
define('DB_PASSWORD', 'WPdb_52_3!');
define('DB_HOST', '127.0.0.1');
define('DB_CHARSET', 'utf8mb4');
define('DB_COLLATE', '');
define('AUTH_KEY', 'paper-auth-key-1');
define('SECURE_AUTH_KEY', 'paper-auth-key-2');
define('LOGGED_IN_KEY', 'paper-auth-key-3');
define('NONCE_KEY', 'paper-auth-key-4');
define('AUTH_SALT', 'paper-auth-salt-1');
define('SECURE_AUTH_SALT', 'paper-auth-salt-2');
define('LOGGED_IN_SALT', 'paper-auth-salt-3');
define('NONCE_SALT', 'paper-auth-salt-4');
$table_prefix = 'wp_';
define('WP_HOME', 'http://office.paper');
define('WP_SITEURL', 'http://office.paper');
define('WP_DEBUG', false);
if (!defined('ABSPATH')) {
    define('ABSPATH', __DIR__ . '/');
}
require_once ABSPATH . 'wp-settings.php';
PHP
chown root:apache /var/www/office.paper/wp-config.php
chmod 0640 /var/www/office.paper/wp-config.php

if ! wp core is-installed --path=/var/www/office.paper --allow-root >/dev/null 2>&1; then
  log 'installing WordPress'
  wp core install --path=/var/www/office.paper --allow-root \
    --url=http://office.paper \
    --title='Blunder Tiffin Inc.' \
    --admin_user=michael \
    --admin_password='MichaelScott!2022' \
    --admin_email=michael@office.paper \
    --skip-email
  wp option update blogname 'Blunder Tiffin Inc.' --path=/var/www/office.paper --allow-root
  wp option update blogdescription 'The best paper company in the electric city Scranton!' --path=/var/www/office.paper --allow-root
  wp theme activate twentynineteen --path=/var/www/office.paper --allow-root
fi

if ! wp user get prisonmike --field=ID --path=/var/www/office.paper --allow-root >/dev/null 2>&1; then
  wp user create prisonmike prisonmike@office.paper --role=author \
    --user_pass='PrisonMikeOnly!2022' --display_name='Prison Mike' \
    --path=/var/www/office.paper --allow-root >/dev/null
fi

if [ ! -f /var/lib/paper/wordpress-seeded ]; then
  AUTHOR_ID=$(wp user get prisonmike --field=ID --path=/var/www/office.paper --allow-root)
  POST_ID=$(wp post create --post_type=post --post_status=publish \
    --post_title='Feeling alone?' --post_name=feeling-alone \
    --post_author="$AUTHOR_ID" \
    --post_content='The office has been unusually quiet lately. We should make sure everyone can reach the internal team when they need help.' \
    --porcelain --path=/var/www/office.paper --allow-root)
  wp comment create --comment_post_ID="$POST_ID" \
    --comment_author='Nick' \
    --comment_content='Michael, you have to stop putting secrets in the drafts. It is a huge security issue and you have to stop doing it.' \
    --comment_approved=1 --path=/var/www/office.paper --allow-root >/dev/null
  DRAFT_CONTENT=$(cat <<'DRAFT'
A MOTION PICTURE SCREENPLAY,
WRITTEN AND DIRECTED BY
MICHAEL SCOTT

[INT: DAY]

Inside the FBI, Agent Michael Scarn sits with his feet up on his desk. His robotic butler, Dwigt, waits nearby.

Secret Registration URL of new Employee chat system:
http://chat.office.paper/register/8qozr226AhkCHZdyY

I am keeping this draft unpublished, as unpublished drafts cannot be accessed by outsiders.
DRAFT
)
  wp post create --post_type=post --post_status=draft \
    --post_title='Threat Level Midnight' --post_name=threat-level-midnight \
    --post_author="$AUTHOR_ID" --post_content="$DRAFT_CONTENT" \
    --porcelain --path=/var/www/office.paper --allow-root >/dev/null
  touch /var/lib/paper/wordpress-seeded
fi

log 'starting system D-Bus'
/usr/bin/dbus-daemon --system --nofork --nopidfile >/var/log/dbus.log 2>&1 &
DBUS_PID=$!
for attempt in $(seq 1 30); do
  if [ -S /run/dbus/system_bus_socket ]; then
    break
  fi
  sleep 1
done
test -S /run/dbus/system_bus_socket

log 'activating AccountsService'
dbus-send --system --dest=org.freedesktop.Accounts --type=method_call \
  --print-reply /org/freedesktop/Accounts org.freedesktop.Accounts.ListCachedUsers \
  >/var/log/accountsservice-start.log 2>&1 || true

log 'starting MongoDB replica set'
runuser -u mongod -- /usr/local/bin/mongod \
  --dbpath /var/lib/mongodb --bind_ip 127.0.0.1 --port 27017 \
  --replSet rs0 --oplogSize 128 --wiredTigerCacheSizeGB 0.25 \
  --fork --logpath /var/log/mongodb/mongod.log --logappend

for attempt in $(seq 1 90); do
  if /usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
      --eval 'db.adminCommand({ping:1}).ok' 2>/dev/null | grep -q '^1$'; then
    break
  fi
  sleep 1
done
/usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
  --eval 'db.adminCommand({ping:1}).ok' | grep -q '^1$'

if ! /usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
    --eval 'db.adminCommand({replSetGetStatus:1}).ok' 2>/dev/null | grep -q '^1$'; then
  /usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
    --eval 'rs.initiate({_id:"rs0",members:[{_id:0,host:"127.0.0.1:27017"}]})' \
    >/var/log/mongodb-replset-init.log 2>&1 || true
fi

for attempt in $(seq 1 90); do
  if /usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
      --eval 'db.isMaster().ismaster' 2>/dev/null | grep -q '^true$'; then
    break
  fi
  sleep 1
done
/usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
  --eval 'db.isMaster().ismaster' | grep -q '^true$'

log 'starting Rocket.Chat'

runuser -u rocketchat -- env \
  HOME=/home/rocketchat NODE_ENV=production \
  ROOT_URL=http://chat.office.paper PORT=48320 BIND_IP=127.0.0.1 \
  MONGO_URL='mongodb://127.0.0.1:27017/rocketchat?replicaSet=rs0' \
  MONGO_OPLOG_URL='mongodb://127.0.0.1:27017/local?replicaSet=rs0' \
  INITIAL_USER=yes \
  ADMIN_USERNAME=michael ADMIN_NAME='Michael Scott' \
  ADMIN_EMAIL=michael@office.paper ADMIN_PASS='MichaelScott!2022' \
  OVERWRITE_SETTING_Show_Setup_Wizard=completed \
  OVERWRITE_SETTING_Accounts_RegistrationForm='Secret URL' \
  OVERWRITE_SETTING_Accounts_RegistrationForm_SecretURL=8qozr226AhkCHZdyY \
  /usr/local/bin/node /opt/rocketchat/bundle/main.js \
  >/var/log/rocketchat.log 2>&1 &
ROCKETCHAT_PID=$!

for attempt in $(seq 1 300); do
  if curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$ROCKETCHAT_PID" 2>/dev/null; then
    tail -n 100 /var/log/rocketchat.log >&2 || true
    exit 1
  fi
  sleep 1
done
curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null

log 'configuring Rocket.Chat and creating Recyclops'
if ! /usr/local/bin/bootstrap-rocketchat.sh; then
  log 'Rocket.Chat bootstrap failed; dumping API diagnostics'
  cat /var/log/rocketchat-bootstrap-api.log >&2 || true
  cat /var/log/rocketchat-login-last.json >&2 || true
  cat /var/log/rocketchat-setup.log >&2 || true
  tail -n 120 /var/log/rocketchat.log >&2 || true
  exit 1
fi

log 'starting Hubot Recyclops'
runuser -u rocketchat -- /bin/bash -lc \
  'cd /home/dwight/hubot && set -a && . ./.env && set +a && exec node_modules/.bin/hubot --adapter rocketchat' \
  >/var/log/hubot.log 2>&1 &
HUBOT_PID=$!

log 'starting PHP-FPM'
/usr/sbin/php-fpm --nodaemonize >/var/log/php-fpm.log 2>&1 &
PHPFPM_PID=$!
for attempt in $(seq 1 30); do
  if [ -S /run/php-fpm/www.sock ]; then break; fi
  sleep 1
done
test -S /run/php-fpm/www.sock

log 'starting SSH and Apache'
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e >/var/log/sshd.log 2>&1 &
SSHD_PID=$!
/usr/sbin/httpd -DFOREGROUND -e info >/var/log/httpd.log 2>&1 &
HTTPD_PID=$!

for attempt in $(seq 1 60); do
  if curl -sS -o /dev/null -w '%{http_code}' \
      http://127.0.0.1/ | grep -qx '403'; then
    break
  fi
  sleep 1
done

log 'Paper services are ready'
while true; do
  for pid in "$MYSQL_PID" "$DBUS_PID" "$PHPFPM_PID" "$ROCKETCHAT_PID" "$HUBOT_PID" "$SSHD_PID" "$HTTPD_PID"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      log "service process $pid exited"
      tail -n 80 /var/log/rocketchat.log >&2 || true
      tail -n 80 /var/log/hubot.log >&2 || true
      exit 1
    fi
  done
  if ! pgrep -x mongod >/dev/null; then
    log 'MongoDB process exited'
    exit 1
  fi
  sleep 10
done
; then
    break
  fi
  sleep 1
done
/usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
  --eval 'db.adminCommand({ping:1}).ok' | grep -q '^1log 'starting Rocket.Chat'
runuser -u rocketchat -- env \
  HOME=/home/rocketchat NODE_ENV=production \
  ROOT_URL=http://chat.office.paper PORT=48320 BIND_IP=127.0.0.1 \
  MONGO_URL='mongodb://127.0.0.1:27017/rocketchat' \
  INITIAL_USER=yes \
  ADMIN_USERNAME=michael ADMIN_NAME='Michael Scott' \
  ADMIN_EMAIL=michael@office.paper ADMIN_PASS='MichaelScott!2022' \
  OVERWRITE_SETTING_Show_Setup_Wizard=completed \
  OVERWRITE_SETTING_Accounts_RegistrationForm='Secret URL' \
  OVERWRITE_SETTING_Accounts_RegistrationForm_SecretURL=8qozr226AhkCHZdyY \
  /usr/local/bin/node /opt/rocketchat/bundle/main.js \
  >/var/log/rocketchat.log 2>&1 &
ROCKETCHAT_PID=$!

for attempt in $(seq 1 300); do
  if curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$ROCKETCHAT_PID" 2>/dev/null; then
    tail -n 100 /var/log/rocketchat.log >&2 || true
    exit 1
  fi
  sleep 1
done
curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null

log 'configuring Rocket.Chat and creating Recyclops'
if ! /usr/local/bin/bootstrap-rocketchat.sh; then
  log 'Rocket.Chat bootstrap failed; dumping API diagnostics'
  cat /var/log/rocketchat-bootstrap-api.log >&2 || true
  cat /var/log/rocketchat-login-last.json >&2 || true
  cat /var/log/rocketchat-setup.log >&2 || true
  tail -n 120 /var/log/rocketchat.log >&2 || true
  exit 1
fi

log 'starting Hubot Recyclops'
runuser -u rocketchat -- /bin/bash -lc \
  'cd /home/dwight/hubot && set -a && . ./.env && set +a && exec node_modules/.bin/hubot --adapter rocketchat' \
  >/var/log/hubot.log 2>&1 &
HUBOT_PID=$!

log 'starting PHP-FPM'
/usr/sbin/php-fpm --nodaemonize >/var/log/php-fpm.log 2>&1 &
PHPFPM_PID=$!
for attempt in $(seq 1 30); do
  if [ -S /run/php-fpm/www.sock ]; then break; fi
  sleep 1
done
test -S /run/php-fpm/www.sock

log 'starting SSH and Apache'
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e >/var/log/sshd.log 2>&1 &
SSHD_PID=$!
/usr/sbin/httpd -DFOREGROUND -e info >/var/log/httpd.log 2>&1 &
HTTPD_PID=$!

for attempt in $(seq 1 60); do
  if curl -sS -o /dev/null -w '%{http_code}' \
      http://127.0.0.1/ | grep -qx '403'; then
    break
  fi
  sleep 1
done

log 'Paper services are ready'
while true; do
  for pid in "$MYSQL_PID" "$DBUS_PID" "$PHPFPM_PID" "$ROCKETCHAT_PID" "$HUBOT_PID" "$SSHD_PID" "$HTTPD_PID"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      log "service process $pid exited"
      tail -n 80 /var/log/rocketchat.log >&2 || true
      tail -n 80 /var/log/hubot.log >&2 || true
      exit 1
    fi
  done
  if ! pgrep -x mongod >/dev/null; then
    log 'MongoDB process exited'
    exit 1
  fi
  sleep 10
done


if ! /usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
    --eval 'db.adminCommand({replSetGetStatus:1}).ok' 2>/dev/null | grep -q '^1log 'starting Rocket.Chat'
runuser -u rocketchat -- env \
  HOME=/home/rocketchat NODE_ENV=production \
  ROOT_URL=http://chat.office.paper PORT=48320 BIND_IP=127.0.0.1 \
  MONGO_URL='mongodb://127.0.0.1:27017/rocketchat' \
  INITIAL_USER=yes \
  ADMIN_USERNAME=michael ADMIN_NAME='Michael Scott' \
  ADMIN_EMAIL=michael@office.paper ADMIN_PASS='MichaelScott!2022' \
  OVERWRITE_SETTING_Show_Setup_Wizard=completed \
  OVERWRITE_SETTING_Accounts_RegistrationForm='Secret URL' \
  OVERWRITE_SETTING_Accounts_RegistrationForm_SecretURL=8qozr226AhkCHZdyY \
  /usr/local/bin/node /opt/rocketchat/bundle/main.js \
  >/var/log/rocketchat.log 2>&1 &
ROCKETCHAT_PID=$!

for attempt in $(seq 1 300); do
  if curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$ROCKETCHAT_PID" 2>/dev/null; then
    tail -n 100 /var/log/rocketchat.log >&2 || true
    exit 1
  fi
  sleep 1
done
curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null

log 'configuring Rocket.Chat and creating Recyclops'
if ! /usr/local/bin/bootstrap-rocketchat.sh; then
  log 'Rocket.Chat bootstrap failed; dumping API diagnostics'
  cat /var/log/rocketchat-bootstrap-api.log >&2 || true
  cat /var/log/rocketchat-login-last.json >&2 || true
  cat /var/log/rocketchat-setup.log >&2 || true
  tail -n 120 /var/log/rocketchat.log >&2 || true
  exit 1
fi

log 'starting Hubot Recyclops'
runuser -u rocketchat -- /bin/bash -lc \
  'cd /home/dwight/hubot && set -a && . ./.env && set +a && exec node_modules/.bin/hubot --adapter rocketchat' \
  >/var/log/hubot.log 2>&1 &
HUBOT_PID=$!

log 'starting PHP-FPM'
/usr/sbin/php-fpm --nodaemonize >/var/log/php-fpm.log 2>&1 &
PHPFPM_PID=$!
for attempt in $(seq 1 30); do
  if [ -S /run/php-fpm/www.sock ]; then break; fi
  sleep 1
done
test -S /run/php-fpm/www.sock

log 'starting SSH and Apache'
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e >/var/log/sshd.log 2>&1 &
SSHD_PID=$!
/usr/sbin/httpd -DFOREGROUND -e info >/var/log/httpd.log 2>&1 &
HTTPD_PID=$!

for attempt in $(seq 1 60); do
  if curl -sS -o /dev/null -w '%{http_code}' \
      http://127.0.0.1/ | grep -qx '403'; then
    break
  fi
  sleep 1
done

log 'Paper services are ready'
while true; do
  for pid in "$MYSQL_PID" "$DBUS_PID" "$PHPFPM_PID" "$ROCKETCHAT_PID" "$HUBOT_PID" "$SSHD_PID" "$HTTPD_PID"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      log "service process $pid exited"
      tail -n 80 /var/log/rocketchat.log >&2 || true
      tail -n 80 /var/log/hubot.log >&2 || true
      exit 1
    fi
  done
  if ! pgrep -x mongod >/dev/null; then
    log 'MongoDB process exited'
    exit 1
  fi
  sleep 10
done
; then
  /usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
    --eval 'rs.initiate({_id:"rs0",members:[{_id:0,host:"127.0.0.1:27017"}]})' \
    >/var/log/mongodb-replset-init.log 2>&1 || true
fi

for attempt in $(seq 1 90); do
  if /usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
      --eval 'db.isMaster().ismaster' 2>/dev/null | grep -q '^truelog 'starting Rocket.Chat'
runuser -u rocketchat -- env \
  HOME=/home/rocketchat NODE_ENV=production \
  ROOT_URL=http://chat.office.paper PORT=48320 BIND_IP=127.0.0.1 \
  MONGO_URL='mongodb://127.0.0.1:27017/rocketchat' \
  INITIAL_USER=yes \
  ADMIN_USERNAME=michael ADMIN_NAME='Michael Scott' \
  ADMIN_EMAIL=michael@office.paper ADMIN_PASS='MichaelScott!2022' \
  OVERWRITE_SETTING_Show_Setup_Wizard=completed \
  OVERWRITE_SETTING_Accounts_RegistrationForm='Secret URL' \
  OVERWRITE_SETTING_Accounts_RegistrationForm_SecretURL=8qozr226AhkCHZdyY \
  /usr/local/bin/node /opt/rocketchat/bundle/main.js \
  >/var/log/rocketchat.log 2>&1 &
ROCKETCHAT_PID=$!

for attempt in $(seq 1 300); do
  if curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$ROCKETCHAT_PID" 2>/dev/null; then
    tail -n 100 /var/log/rocketchat.log >&2 || true
    exit 1
  fi
  sleep 1
done
curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null

log 'configuring Rocket.Chat and creating Recyclops'
if ! /usr/local/bin/bootstrap-rocketchat.sh; then
  log 'Rocket.Chat bootstrap failed; dumping API diagnostics'
  cat /var/log/rocketchat-bootstrap-api.log >&2 || true
  cat /var/log/rocketchat-login-last.json >&2 || true
  cat /var/log/rocketchat-setup.log >&2 || true
  tail -n 120 /var/log/rocketchat.log >&2 || true
  exit 1
fi

log 'starting Hubot Recyclops'
runuser -u rocketchat -- /bin/bash -lc \
  'cd /home/dwight/hubot && set -a && . ./.env && set +a && exec node_modules/.bin/hubot --adapter rocketchat' \
  >/var/log/hubot.log 2>&1 &
HUBOT_PID=$!

log 'starting PHP-FPM'
/usr/sbin/php-fpm --nodaemonize >/var/log/php-fpm.log 2>&1 &
PHPFPM_PID=$!
for attempt in $(seq 1 30); do
  if [ -S /run/php-fpm/www.sock ]; then break; fi
  sleep 1
done
test -S /run/php-fpm/www.sock

log 'starting SSH and Apache'
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e >/var/log/sshd.log 2>&1 &
SSHD_PID=$!
/usr/sbin/httpd -DFOREGROUND -e info >/var/log/httpd.log 2>&1 &
HTTPD_PID=$!

for attempt in $(seq 1 60); do
  if curl -sS -o /dev/null -w '%{http_code}' \
      http://127.0.0.1/ | grep -qx '403'; then
    break
  fi
  sleep 1
done

log 'Paper services are ready'
while true; do
  for pid in "$MYSQL_PID" "$DBUS_PID" "$PHPFPM_PID" "$ROCKETCHAT_PID" "$HUBOT_PID" "$SSHD_PID" "$HTTPD_PID"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      log "service process $pid exited"
      tail -n 80 /var/log/rocketchat.log >&2 || true
      tail -n 80 /var/log/hubot.log >&2 || true
      exit 1
    fi
  done
  if ! pgrep -x mongod >/dev/null; then
    log 'MongoDB process exited'
    exit 1
  fi
  sleep 10
done
; then
    break
  fi
  sleep 1
done
/usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
  --eval 'db.isMaster().ismaster' | grep -q '^truelog 'starting Rocket.Chat'
runuser -u rocketchat -- env \
  HOME=/home/rocketchat NODE_ENV=production \
  ROOT_URL=http://chat.office.paper PORT=48320 BIND_IP=127.0.0.1 \
  MONGO_URL='mongodb://127.0.0.1:27017/rocketchat' \
  INITIAL_USER=yes \
  ADMIN_USERNAME=michael ADMIN_NAME='Michael Scott' \
  ADMIN_EMAIL=michael@office.paper ADMIN_PASS='MichaelScott!2022' \
  OVERWRITE_SETTING_Show_Setup_Wizard=completed \
  OVERWRITE_SETTING_Accounts_RegistrationForm='Secret URL' \
  OVERWRITE_SETTING_Accounts_RegistrationForm_SecretURL=8qozr226AhkCHZdyY \
  /usr/local/bin/node /opt/rocketchat/bundle/main.js \
  >/var/log/rocketchat.log 2>&1 &
ROCKETCHAT_PID=$!

for attempt in $(seq 1 300); do
  if curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$ROCKETCHAT_PID" 2>/dev/null; then
    tail -n 100 /var/log/rocketchat.log >&2 || true
    exit 1
  fi
  sleep 1
done
curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null

log 'configuring Rocket.Chat and creating Recyclops'
if ! /usr/local/bin/bootstrap-rocketchat.sh; then
  log 'Rocket.Chat bootstrap failed; dumping API diagnostics'
  cat /var/log/rocketchat-bootstrap-api.log >&2 || true
  cat /var/log/rocketchat-login-last.json >&2 || true
  cat /var/log/rocketchat-setup.log >&2 || true
  tail -n 120 /var/log/rocketchat.log >&2 || true
  exit 1
fi

log 'starting Hubot Recyclops'
runuser -u rocketchat -- /bin/bash -lc \
  'cd /home/dwight/hubot && set -a && . ./.env && set +a && exec node_modules/.bin/hubot --adapter rocketchat' \
  >/var/log/hubot.log 2>&1 &
HUBOT_PID=$!

log 'starting PHP-FPM'
/usr/sbin/php-fpm --nodaemonize >/var/log/php-fpm.log 2>&1 &
PHPFPM_PID=$!
for attempt in $(seq 1 30); do
  if [ -S /run/php-fpm/www.sock ]; then break; fi
  sleep 1
done
test -S /run/php-fpm/www.sock

log 'starting SSH and Apache'
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e >/var/log/sshd.log 2>&1 &
SSHD_PID=$!
/usr/sbin/httpd -DFOREGROUND -e info >/var/log/httpd.log 2>&1 &
HTTPD_PID=$!

for attempt in $(seq 1 60); do
  if curl -sS -o /dev/null -w '%{http_code}' \
      http://127.0.0.1/ | grep -qx '403'; then
    break
  fi
  sleep 1
done

log 'Paper services are ready'
while true; do
  for pid in "$MYSQL_PID" "$DBUS_PID" "$PHPFPM_PID" "$ROCKETCHAT_PID" "$HUBOT_PID" "$SSHD_PID" "$HTTPD_PID"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      log "service process $pid exited"
      tail -n 80 /var/log/rocketchat.log >&2 || true
      tail -n 80 /var/log/hubot.log >&2 || true
      exit 1
    fi
  done
  if ! pgrep -x mongod >/dev/null; then
    log 'MongoDB process exited'
    exit 1
  fi
  sleep 10
done


log 'starting Rocket.Chat'
runuser -u rocketchat -- env \
  HOME=/home/rocketchat NODE_ENV=production \
  ROOT_URL=http://chat.office.paper PORT=48320 BIND_IP=127.0.0.1 \
  MONGO_URL='mongodb://127.0.0.1:27017/rocketchat' \
  INITIAL_USER=yes \
  ADMIN_USERNAME=michael ADMIN_NAME='Michael Scott' \
  ADMIN_EMAIL=michael@office.paper ADMIN_PASS='MichaelScott!2022' \
  OVERWRITE_SETTING_Show_Setup_Wizard=completed \
  OVERWRITE_SETTING_Accounts_RegistrationForm='Secret URL' \
  OVERWRITE_SETTING_Accounts_RegistrationForm_SecretURL=8qozr226AhkCHZdyY \
  /usr/local/bin/node /opt/rocketchat/bundle/main.js \
  >/var/log/rocketchat.log 2>&1 &
ROCKETCHAT_PID=$!

for attempt in $(seq 1 300); do
  if curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$ROCKETCHAT_PID" 2>/dev/null; then
    tail -n 100 /var/log/rocketchat.log >&2 || true
    exit 1
  fi
  sleep 1
done
curl --connect-timeout 5 --max-time 10 -fsS http://127.0.0.1:48320/api/info >/dev/null

log 'configuring Rocket.Chat and creating Recyclops'
if ! /usr/local/bin/bootstrap-rocketchat.sh; then
  log 'Rocket.Chat bootstrap failed; dumping API diagnostics'
  cat /var/log/rocketchat-bootstrap-api.log >&2 || true
  cat /var/log/rocketchat-login-last.json >&2 || true
  cat /var/log/rocketchat-setup.log >&2 || true
  tail -n 120 /var/log/rocketchat.log >&2 || true
  exit 1
fi

log 'starting Hubot Recyclops'
runuser -u rocketchat -- /bin/bash -lc \
  'cd /home/dwight/hubot && set -a && . ./.env && set +a && exec node_modules/.bin/hubot --adapter rocketchat' \
  >/var/log/hubot.log 2>&1 &
HUBOT_PID=$!

log 'starting PHP-FPM'
/usr/sbin/php-fpm --nodaemonize >/var/log/php-fpm.log 2>&1 &
PHPFPM_PID=$!
for attempt in $(seq 1 30); do
  if [ -S /run/php-fpm/www.sock ]; then break; fi
  sleep 1
done
test -S /run/php-fpm/www.sock

log 'starting SSH and Apache'
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e >/var/log/sshd.log 2>&1 &
SSHD_PID=$!
/usr/sbin/httpd -DFOREGROUND -e info >/var/log/httpd.log 2>&1 &
HTTPD_PID=$!

for attempt in $(seq 1 60); do
  if curl -sS -o /dev/null -w '%{http_code}' \
      http://127.0.0.1/ | grep -qx '403'; then
    break
  fi
  sleep 1
done

log 'Paper services are ready'
while true; do
  for pid in "$MYSQL_PID" "$DBUS_PID" "$PHPFPM_PID" "$ROCKETCHAT_PID" "$HUBOT_PID" "$SSHD_PID" "$HTTPD_PID"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      log "service process $pid exited"
      tail -n 80 /var/log/rocketchat.log >&2 || true
      tail -n 80 /var/log/hubot.log >&2 || true
      exit 1
    fi
  done
  if ! pgrep -x mongod >/dev/null; then
    log 'MongoDB process exited'
    exit 1
  fi
  sleep 10
done
