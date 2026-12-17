#!/bin/sh
set -eu
umask 027

# The versioned Flag is baked into the image and written into the
# administrator-only internal note by the application's formal seed.
# The entrypoint never generates or rotates it.
if [ ! -s /opt/dom-xss/private/flag.txt ] || ! grep -Eq '^TTP\{[a-z2-7]{16}\}$' /opt/dom-xss/private/flag.txt; then
  echo "dom-xss: missing or invalid baked Flag" >&2
  exit 1
fi

mkdir -p /var/lib/dom-xss /run/dom-xss/queue /run/dom-xss/shared /run/dom-xss/profiles
chown domapp:domapp /var/lib/dom-xss
chown domapp:dombot /run/dom-xss/queue /run/dom-xss/shared
chmod 2770 /run/dom-xss/queue /run/dom-xss/shared
# Root-owned but bot-group-writable: the entrypoint and healthcheck run
# as root, which may have no CAP_DAC_OVERRIDE under --cap-drop ALL, so
# root must reach bot.ready through ordinary owner permissions while
# domapp stays locked out.
chown root:dombot /run/dom-xss/profiles
chmod 2770 /run/dom-xss/profiles

web_pid=''
bot_pid=''
# kill -0 needs CAP_KILL or a matching uid; under --cap-drop ALL root
# has neither for the privilege-dropped children, so probe /proc.
alive() { [ -n "$1" ] && [ -d "/proc/$1" ]; }
shutdown() {
  [ -z "$web_pid" ] || kill "$web_pid" 2>/dev/null || true
  [ -z "$bot_pid" ] || kill "$bot_pid" 2>/dev/null || true
  [ -z "$web_pid" ] || wait "$web_pid" 2>/dev/null || true
  [ -z "$bot_pid" ] || wait "$bot_pid" 2>/dev/null || true
}
trap shutdown TERM INT EXIT

HOME=/home/domapp su-exec domapp python3 /srv/dom-xss/server.py &
web_pid=$!
# Wait until the app has seeded the database and written the bot password.
attempt=0
until curl -fsS http://127.0.0.1:8080/healthz >/dev/null 2>&1; do
  attempt=$((attempt + 1))
  if [ "$attempt" -gt 60 ] || ! alive "$web_pid"; then
    echo "dom-xss: web app failed to become healthy" >&2
    exit 1
  fi
  sleep 1
done
rm -f /run/dom-xss/profiles/bot.ready
HOME=/home/dombot XDG_CONFIG_HOME=/home/dombot/.config XDG_CACHE_HOME=/home/dombot/.cache su-exec dombot python3 /opt/dom-xss/bot/review.py &
bot_pid=$!
while alive "$web_pid" && alive "$bot_pid"; do sleep 1; done
exit 1
