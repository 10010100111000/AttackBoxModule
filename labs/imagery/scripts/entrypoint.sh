#!/bin/bash
set -euo pipefail

APP_ROOT=/home/web/web
RUNTIME=/run/imagery
mkdir -p "$RUNTIME" /run/sshd /var/backup "$APP_ROOT/uploads" "$APP_ROOT/logs"
chown root:imagerybot "$RUNTIME"
chmod 0775 "$RUNTIME"
rm -f "$RUNTIME/bot.ready"
chmod 0755 "$APP_ROOT" "$APP_ROOT/uploads" "$APP_ROOT/logs"

if [ ! -s "$APP_ROOT/db.json" ]; then
  cp /opt/imagery/seed/live-db.json "$APP_ROOT/db.json"
fi
chown web:web "$APP_ROOT/db.json"
chmod 0640 "$APP_ROOT/db.json"

ADMIN_PASSWORD="${IMAGERY_ADMIN_PASSWORD:-$(openssl rand -hex 18)}"
printf '%s\n' "$ADMIN_PASSWORD" > "$RUNTIME/reviewer-password"
chown root:imagerybot "$RUNTIME/reviewer-password"
chmod 0440 "$RUNTIME/reviewer-password"
python3 /opt/imagery/scripts/set_admin_password.py "$ADMIN_PASSWORD"

openssl rand -hex 32 > "$RUNTIME/secret.key"
chown web:web "$RUNTIME/secret.key"
chmod 0400 "$RUNTIME/secret.key"

mkdir -p "$RUNTIME/browser-profile"
chown -R imagerybot:imagerybot "$RUNTIME/browser-profile"
chown -R web:web "$APP_ROOT/uploads" "$APP_ROOT/logs"
chmod 0750 /home/mark

ssh-keygen -A
/usr/sbin/sshd
/usr/sbin/cron

su -s /bin/sh -c 'cd /home/web/web && exec python3 app.py' web &
web_pid=$!
su -s /bin/sh -c 'exec python3 /opt/imagery/bot/review.py' imagerybot &
bot_pid=$!

shutdown() {
  kill "$web_pid" "$bot_pid" 2>/dev/null || true
  wait "$web_pid" "$bot_pid" 2>/dev/null || true
}
trap shutdown TERM INT

while kill -0 "$web_pid" 2>/dev/null && kill -0 "$bot_pid" 2>/dev/null; do
  sleep 1
done
exit 1
