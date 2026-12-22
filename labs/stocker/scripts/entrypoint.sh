#!/usr/bin/env bash
set -euo pipefail
mkdir -p /var/run/sshd /var/lib/mongodb /var/log/mongodb
chown -R mongodb:mongodb /var/lib/mongodb /var/log/mongodb

# Bootstrap the application account while MongoDB is bound to loopback only.
mongod --bind_ip 127.0.0.1 --port 27017 --dbpath /var/lib/mongodb --logpath /var/log/mongodb/mongod.log --fork --wiredTigerCacheSizeGB 0.25
for attempt in $(seq 1 30); do
  if mongo --quiet admin --eval "db.adminCommand('ping').ok" 2>/dev/null | grep -q '^1$'; then break; fi
  sleep 1
done
EXISTS="$(mongo --quiet admin --eval "db.getUser('dev') ? 1 : 0" 2>/dev/null | tail -n 1)"
if [ "$EXISTS" != "1" ]; then
  mongo --quiet admin --eval "db.createUser({user:'dev',pwd:'IHeardPassphrasesArePrettySecure',roles:[{role:'readWrite',db:'dev'}]})"
fi
mongo --quiet admin --eval "db.shutdownServer()" >/dev/null 2>&1 || true
for attempt in $(seq 1 30); do
  if ! pgrep -x mongod >/dev/null; then break; fi
  sleep 1
done

mongod --auth --bind_ip 127.0.0.1 --port 27017 --dbpath /var/lib/mongodb --logpath /var/log/mongodb/mongod.log --fork --wiredTigerCacheSizeGB 0.25
for attempt in $(seq 1 30); do
  if mongo --quiet admin --eval "db.auth('dev','IHeardPassphrasesArePrettySecure') && db.adminCommand('ping').ok" 2>/dev/null | grep -q '^1$'; then break; fi
  sleep 1
done
mongo --quiet admin --eval "db.auth('dev','IHeardPassphrasesArePrettySecure') && db.adminCommand('ping').ok" 2>/dev/null | grep -q '^1$'

APP_PASSWORD="$(sed -n 's/.*mongodb:\/\/dev:\([^@]*\)@.*/\1/p' /var/www/dev/index.js | head -n 1)"
test -n "$APP_PASSWORD"
printf 'angoose:%s\n' "$APP_PASSWORD" | chpasswd
ssh-keygen -A
runuser -u www-data -- env HOME=/var/www PUPPETEER_CACHE_DIR=/opt/puppeteer node /var/www/dev/seed.js
service nginx start
runuser -u www-data -- env HOME=/var/www PUPPETEER_CACHE_DIR=/opt/puppeteer node /var/www/dev/index.js >> /var/log/stocker-app.log 2>&1 &
APP_PID=$!
for attempt in $(seq 1 40); do
  if curl -fsS -H 'Host: dev.stocker.ttp' http://127.0.0.1/health >/dev/null; then break; fi
  sleep 1
done
curl -fsS -H 'Host: dev.stocker.ttp' http://127.0.0.1/health >/dev/null
/usr/sbin/sshd -D -e &
SSHD_PID=$!

shutdown_services() {
  trap - TERM INT
  service nginx stop >/dev/null 2>&1 || true
  kill -TERM "$SSHD_PID" 2>/dev/null || true
  kill -TERM "$APP_PID" 2>/dev/null || true
  wait "$APP_PID" 2>/dev/null || true
  mongo --quiet admin --eval "db.auth('dev','IHeardPassphrasesArePrettySecure') && db.shutdownServer()" >/dev/null 2>&1 || true
  wait "$SSHD_PID" 2>/dev/null || true
}

trap shutdown_services TERM INT
wait "$SSHD_PID" || true
