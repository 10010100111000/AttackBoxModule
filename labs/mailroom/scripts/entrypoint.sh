#!/usr/bin/env bash
set -euo pipefail
umask 077

mkdir -p /var/lib/mailroom /data/db /run/sshd /var/lib/gitea/data /var/lib/gitea/custom \
  /var/www/mailroom/inquiries /var/mail /var/log/apache2
chmod 0700 /var/lib/mailroom
chown -R mongodb:mongodb /data/db
touch /var/log/mongod.log
chown mongodb:mongodb /var/log/mongod.log

if [ ! -s /var/lib/mailroom/secrets.env ]; then
  {
    printf 'MAILROOM_TRISTAN_PASSWORD=%s\n' "$(openssl rand -hex 6)"
    printf 'MAILROOM_MATTHEW_PASSWORD=%s\n' "$(openssl rand -hex 10)"
    printf 'MAILROOM_ROOT_PASSWORD=%s\n' "$(openssl rand -hex 12)"
    printf 'MAILROOM_KEEPASS_MASTER=%s\n' "$(openssl rand -hex 12)"
    printf 'MAILROOM_GITEA_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 12)"
  } > /var/lib/mailroom/secrets.env
fi
chmod 0600 /var/lib/mailroom/secrets.env
source /var/lib/mailroom/secrets.env

printf 'tristan:%s\n' "$MAILROOM_TRISTAN_PASSWORD" | chpasswd
printf 'matthew:%s\n' "$MAILROOM_MATTHEW_PASSWORD" | chpasswd
printf 'root:%s\n' "$MAILROOM_ROOT_PASSWORD" | chpasswd
usermod -aG mailroom-mail tristan
touch /var/mail/tristan
chown tristan:mailroom-mail /var/mail/tristan
chmod 0660 /var/mail/tristan

install -o matthew -g matthew -m 0640 /opt/mailroom/flags/user.txt /home/matthew/user.txt
install -o root -g root -m 0600 /opt/mailroom/flags/root.txt /root/root.txt
install -o www-data -g www-data -m 0640 /opt/mailroom/flags/web.txt /var/www/mailroom/web.txt
printf '%s\n' "$MAILROOM_KEEPASS_MASTER" > /root/.mailroom-kpcli-master
chown root:root /root/.mailroom-kpcli-master
chmod 0400 /root/.mailroom-kpcli-master

runuser -u mongodb -- mongod --dbpath /data/db --bind_ip 127.0.0.1 --logpath /var/log/mongod.log --logappend &
MONGO_PID=$!
mongo_ready=0
for _ in $(seq 1 60); do
  if mongosh --quiet --eval "db.runCommand({ ping: 1 })" >/dev/null 2>&1; then
    mongo_ready=1
    break
  fi
  if ! kill -0 "$MONGO_PID" 2>/dev/null; then
    cat /var/log/mongod.log >&2
    exit 1
  fi
  sleep 1
done
if [ "$mongo_ready" != 1 ]; then
  cat /var/log/mongod.log >&2
  exit 1
fi

MAILROOM_TRISTAN_PASSWORD="$MAILROOM_TRISTAN_PASSWORD" php /opt/mailroom/scripts/seed.php
MAILROOM_KEEPASS_MASTER="$MAILROOM_KEEPASS_MASTER" \
MAILROOM_ROOT_PASSWORD="$MAILROOM_ROOT_PASSWORD" \
MAILROOM_MATTHEW_PASSWORD="$MAILROOM_MATTHEW_PASSWORD" \
MAILROOM_GITEA_ADMIN_PASSWORD="$MAILROOM_GITEA_ADMIN_PASSWORD" \
  /opt/mailroom/venv/bin/python /opt/mailroom/scripts/create_keepass.py

if ! grep -q 'mailroom.ttp' /etc/hosts; then
  printf '127.0.0.1 mailroom.ttp git.mailroom.ttp staff-review-panel.mailroom.ttp gitea\n' >> /etc/hosts
fi
ssh-keygen -A

chown -R gitea:gitea /var/lib/gitea
if [ ! -s /var/lib/gitea/data/internal_token ]; then
  openssl rand -hex 32 > /var/lib/gitea/data/internal_token
fi
chown gitea:gitea /var/lib/gitea/data/internal_token
chmod 0600 /var/lib/gitea/data/internal_token
if [ ! -s /var/lib/gitea/data/secret_key ]; then
  openssl rand -hex 32 > /var/lib/gitea/data/secret_key
fi
chown gitea:gitea /var/lib/gitea/data/secret_key
chmod 0600 /var/lib/gitea/data/secret_key
if [ ! -s /var/lib/gitea/data/jwt_secret ]; then
  openssl rand -base64 32 | tr '+/' '-_' | tr -d '=\n' > /var/lib/gitea/data/jwt_secret
fi
chown gitea:gitea /var/lib/gitea/data/jwt_secret
chmod 0600 /var/lib/gitea/data/jwt_secret
chown root:gitea /etc/gitea/app.ini
runuser -u gitea -- env HOME=/var/lib/gitea /usr/local/bin/gitea --config /etc/gitea/app.ini web \
  >/var/log/gitea.log 2>&1 &
GITEA_PID=$!

gitea_ready=0
for _ in $(seq 1 90); do
  if curl -fsS -H 'Host: git.mailroom.ttp' http://127.0.0.1:3000/ >/dev/null 2>&1; then
    gitea_ready=1
    break
  fi
  if ! kill -0 "$GITEA_PID" 2>/dev/null; then
    cat /var/log/gitea.log >&2
    exit 1
  fi
  sleep 1
done
if [ "$gitea_ready" != 1 ]; then
  cat /var/log/gitea.log >&2
  exit 1
fi

if ! curl -fsS -u "administrator:$MAILROOM_GITEA_ADMIN_PASSWORD" -H "Host: git.mailroom.ttp" http://127.0.0.1:3000/api/v1/user >/dev/null 2>&1; then
  runuser -u gitea -- env HOME=/var/lib/gitea /usr/local/bin/gitea --config /etc/gitea/app.ini admin user create \
    --username administrator --password "$MAILROOM_GITEA_ADMIN_PASSWORD" \
    --email administrator@mailroom.ttp --admin --must-change-password=false
fi
if ! curl -fsS -u "matthew:$MAILROOM_MATTHEW_PASSWORD" -H "Host: git.mailroom.ttp" http://127.0.0.1:3000/api/v1/user >/dev/null 2>&1; then
  runuser -u gitea -- env HOME=/var/lib/gitea /usr/local/bin/gitea --config /etc/gitea/app.ini admin user create \
    --username matthew --password "$MAILROOM_MATTHEW_PASSWORD" \
    --email matthew@mailroom.ttp --must-change-password=false
fi

if ! curl -fsS -H "Host: git.mailroom.ttp" http://127.0.0.1:3000/api/v1/repos/matthew/staffroom >/dev/null 2>&1; then
  curl -fsS -u "administrator:$MAILROOM_GITEA_ADMIN_PASSWORD" \
    -H 'Content-Type: application/json' \
    -H 'Host: git.mailroom.ttp' \
    -X POST \
    -d '{"name":"staffroom","private":false,"auto_init":false,"default_branch":"main"}' \
    http://127.0.0.1:3000/api/v1/admin/users/matthew/repos >/dev/null
fi

if [ ! -d /var/www/staffroom/.git ]; then
  rm -rf /var/www/staffroom
  mkdir -p /var/www/staffroom
  cp -a /opt/mailroom/app/staff/. /var/www/staffroom/
  git -C /var/www/staffroom init -b main
  git -C /var/www/staffroom config user.name Matthew
  git -C /var/www/staffroom config user.email matthew@mailroom.ttp
  git -C /var/www/staffroom add .
  git -C /var/www/staffroom commit -m 'Add staff review panel'
  git -C /var/www/staffroom remote add origin \
    "http://matthew:$MAILROOM_MATTHEW_PASSWORD@git.mailroom.ttp:3000/matthew/staffroom.git"
  git -C /var/www/staffroom push -u origin main
fi
git -C /var/www/staffroom remote set-url origin \
  "http://matthew:$MAILROOM_MATTHEW_PASSWORD@git.mailroom.ttp:3000/matthew/staffroom.git"
chown -R root:www-data /var/www/staffroom
find /var/www/staffroom -type d -exec chmod 0750 {} \;
find /var/www/staffroom -type f -exec chmod 0640 {} \;
chown root:www-data /var/www/staffroom/.git/config
chmod 0640 /var/www/staffroom/.git/config
chown -R www-data:www-data /var/www/mailroom
chmod 0750 /var/www/mailroom/inquiries

apache2ctl configtest
/usr/sbin/sshd -D -e >/var/log/sshd.log 2>&1 &
SSHD_PID=$!
apache2ctl -D FOREGROUND >/var/log/apache2/foreground.log 2>&1 &
APACHE_PID=$!
runuser -u reviewbot -- env HOME=/home/reviewbot NODE_PATH=/opt/mailroom/reviewer/node_modules \
  node /opt/mailroom/reviewer/chromium-reviewer.js >/var/log/mailroom-reviewer.log 2>&1 &
REVIEWER_PID=$!
python3 /opt/mailroom/scripts/kpcli_watch.py >/var/log/mailroom-kpcli-watch.log 2>&1 &
KPCLI_WATCH_PID=$!

unset MAILROOM_TRISTAN_PASSWORD MAILROOM_MATTHEW_PASSWORD MAILROOM_ROOT_PASSWORD \
  MAILROOM_KEEPASS_MASTER MAILROOM_GITEA_ADMIN_PASSWORD

cleanup() {
  kill "$APACHE_PID" "$SSHD_PID" "$REVIEWER_PID" "$KPCLI_WATCH_PID" "$GITEA_PID" "$MONGO_PID" 2>/dev/null || true
}
trap cleanup EXIT

set +e
wait -n "$APACHE_PID" "$SSHD_PID" "$REVIEWER_PID" "$KPCLI_WATCH_PID" "$GITEA_PID" "$MONGO_PID"
status=$?
set -e
echo "Mailroom service exited unexpectedly (status=$status)" >&2
exit "$status"
