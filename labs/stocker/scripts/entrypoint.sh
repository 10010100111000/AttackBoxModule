#!/usr/bin/env bash
set -euo pipefail

mkdir -p /var/run/sshd /var/lib/mongodb /var/log/mongodb
chown -R mongodb:mongodb /var/lib/mongodb /var/log/mongodb

mongod \
  --auth \
  --bind_ip 127.0.0.1 \
  --port 27017 \
  --dbpath /var/lib/mongodb \
  --logpath /var/log/mongodb/mongod.log \
  --fork \
  --wiredTigerCacheSizeGB 0.25

for attempt in $(seq 1 30); do
  if mongo --quiet admin --eval "db.adminCommand('ping').ok" 2>/dev/null | grep -q '^1$'; then
    break
  fi
  sleep 1
done

if ! mongo --quiet admin --eval "db.auth('dev', 'IHeardPassphrasesArePrettySecure')" 2>/dev/null | grep -q '^1$'; then
  mongo --quiet admin --eval "db.createUser({user:'dev',pwd:'IHeardPassphrasesArePrettySecure',roles:[{role:'readWrite',db:'dev'}]})"
fi

APP_PASSWORD="$(sed -n 's/.*mongodb:\/\/dev:\([^@]*\)@.*/\1/p' /var/www/dev/index.js | head -n 1)"
if [ -z "$APP_PASSWORD" ]; then
  echo "Could not derive the local account password from the application source" >&2
  exit 1
fi
printf 'angoose:%s\n' "$APP_PASSWORD" | chpasswd

ssh-keygen -A
runuser -u www-data -- env HOME=/var/www PUPPETEER_CACHE_DIR=/opt/puppeteer node /var/www/dev/seed.js

service nginx start
runuser -u www-data -- env HOME=/var/www PUPPETEER_CACHE_DIR=/opt/puppeteer \
  node /var/www/dev/index.js >> /var/log/stocker-app.log 2>&1 &

for attempt in $(seq 1 40); do
  if curl -fsS -H 'Host: dev.stocker.ttp' http://127.0.0.1/health >/dev/null; then
    break
  fi
  sleep 1
done

if ! curl -fsS -H 'Host: dev.stocker.ttp' http://127.0.0.1/health >/dev/null; then
  echo "Stocker application did not become healthy" >&2
  cat /var/log/stocker-app.log >&2 || true
  exit 1
fi

exec /usr/sbin/sshd -D -e
