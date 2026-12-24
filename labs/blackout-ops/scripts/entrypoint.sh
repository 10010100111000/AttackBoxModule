#!/bin/sh
set -eu
mkdir -p /var/lib/blackout-ops/uploads /run/blackout
if ! grep -q 'blackout.ttp' /etc/hosts; then printf '%s\n' '127.0.0.1 blackout.ttp' >> /etc/hosts; fi
chown -R blackout-web:blackout-web /var/lib/blackout-ops /run/blackout
node /opt/blackout/seed.js
chown -R blackout-web:blackout-web /var/lib/blackout-ops
runuser -u blackout-web -- env NODE_ENV=production PORT=3000 DB_PATH=/var/lib/blackout-ops/app.sqlite UPLOAD_DIR=/var/lib/blackout-ops/uploads FLAG_PATH=/opt/blackout/flags/web.txt PUPPETEER_CACHE_DIR=/opt/puppeteer-cache BOT_APP_ORIGIN=http://127.0.0.1:3000 node /opt/blackout/app.js &
app_pid=$!
openresty -g 'daemon off;' &
proxy_pid=$!
cleanup(){ kill -TERM "$proxy_pid" "$app_pid" 2>/dev/null || true; wait "$proxy_pid" "$app_pid" 2>/dev/null || true; }
trap cleanup TERM INT EXIT
while kill -0 "$app_pid" 2>/dev/null && kill -0 "$proxy_pid" 2>/dev/null; do sleep 1; done
exit 1
