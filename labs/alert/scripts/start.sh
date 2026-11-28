#!/bin/sh
set -eu
umask 027

# The private Web Flag is baked into this versioned image. PHP reads it only
# through the existing loopback-only messages.php path traversal.
if [ ! -s /opt/alert/private/web-flag.txt ] || ! grep -Eq '^TTP\\{[a-z2-7]{16}\\}$' /opt/alert/private/web-flag.txt; then
  echo "Alert: missing or invalid baked Web Flag" >&2
  exit 1
fi
chown www-data:www-data /opt/alert/private/web-flag.txt
chmod 0400 /opt/alert/private/web-flag.txt

mkdir -p /srv/alert/uploads /srv/alert/messages /run/alert/queue /run/alert/profiles
web_pid=''
bot_pid=''
shutdown() {
  [ -z "$web_pid" ] || kill "$web_pid" 2>/dev/null || true
  [ -z "$bot_pid" ] || kill "$bot_pid" 2>/dev/null || true
  [ -z "$web_pid" ] || wait "$web_pid" 2>/dev/null || true
  [ -z "$bot_pid" ] || wait "$bot_pid" 2>/dev/null || true
}
trap shutdown TERM INT EXIT
su-exec www-data php -S 0.0.0.0:8080 -t /srv/alert >/dev/null 2>&1 &
web_pid=$!
su-exec alertbot python3 /opt/alert/bot/review.py &
bot_pid=$!
while kill -0 "$web_pid" 2>/dev/null && kill -0 "$bot_pid" 2>/dev/null; do sleep 1; done
exit 1
