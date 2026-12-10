#!/bin/sh
set -eu
ready=0
for attempt in $(seq 1 60); do
  if mariadb --protocol=tcp -h127.0.0.1 -udeveloper -p'#J!:F9Zt2u' strapi -Nse 'SELECT 1' >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
test "$ready" -eq 1
cd /opt/strapi/myapi
exec /usr/local/bin/node /opt/strapi/myapi/node_modules/strapi/bin/strapi.js start
