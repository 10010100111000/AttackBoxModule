#!/bin/sh
set -eu

mkdir -p /var/lib/blackout-ops/uploads /run/blackout
chown -R blackout-web:blackout-web /var/lib/blackout-ops /run/blackout

node /opt/blackout/seed.js
chown -R blackout-web:blackout-web /var/lib/blackout-ops

runuser -u blackout-web -- env \
  HOME=/home/blackout-web \
  PATH=/usr/local/bin:/usr/bin:/bin \
  NODE_ENV=production \
  PORT=3000 \
  DB_PATH=/var/lib/blackout-ops/app.sqlite \
  UPLOAD_DIR=/var/lib/blackout-ops/uploads \
  FLAG_PATH=/flag.txt \
  PUPPETEER_CACHE_DIR=/opt/puppeteer-cache \
  http_proxy=http://127.0.0.1:9999 \
  https_proxy=http://127.0.0.1:9999 \
  HTTP_PROXY=http://127.0.0.1:9999 \
  HTTPS_PROXY=http://127.0.0.1:9999 \
  no_proxy=127.0.0.1,localhost \
  NO_PROXY=127.0.0.1,localhost \
  BOT_APP_ORIGIN=http://127.0.0.1:1337 \
  node /opt/blackout/app.js &
app_pid=$!

openresty -g 'daemon off;' &
proxy_pid=$!

cleanup() {
  kill -TERM "$proxy_pid" "$app_pid" 2>/dev/null || true
  wait "$proxy_pid" "$app_pid" 2>/dev/null || true
}
trap cleanup TERM INT EXIT

while kill -0 "$app_pid" 2>/dev/null && kill -0 "$proxy_pid" 2>/dev/null; do
  sleep 1
done

exit 1
