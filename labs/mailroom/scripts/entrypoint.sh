#!/usr/bin/env bash
set -euo pipefail

mkdir -p /data/db
mongod --dbpath /data/db --bind_ip 127.0.0.1 --logpath /var/log/mongod.log --fork

for i in $(seq 1 30); do
  if mongosh --quiet --eval "db.runCommand({ ping: 1 })" >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

node /opt/mailroom/scripts/seed.js

node /opt/mailroom/app/public/server.js &
node /opt/mailroom/app/staff/server.js &
node /opt/mailroom/app/git/server.js &
node /opt/mailroom/scripts/reviewer.js &

exec nginx -g "daemon off;"
