#!/usr/bin/env bash
set -euo pipefail

mkdir -p /var/lib/mongodb /var/log/mongodb /var/lib/shoppy/exports
install -d -o jaeger -g jaeger -m 0700 /var/lib/shoppy/exports
chown -R mongodb:mongodb /var/lib/mongodb /var/log/mongodb
chown -R jaeger:jaeger /home/jaeger/ShoppyApp

runuser -u mongodb -- mongod \
  --bind_ip 127.0.0.1 \
  --port 27017 \
  --dbpath /var/lib/mongodb \
  --logpath /var/log/mongodb/mongod.log \
  --fork \
  --wiredTigerCacheSizeGB 0.25

mongo_ready=0
for _ in $(seq 1 30); do
  if runuser -u jaeger -- node -e "const {MongoClient}=require('/home/jaeger/ShoppyApp/app/node_modules/mongodb');const c=new MongoClient('mongodb://127.0.0.1:27017');c.connect().then(()=>c.db('admin').command({ping:1})).then(()=>c.close()).then(()=>process.exit(0)).catch(()=>process.exit(1))" 2>/dev/null; then
    mongo_ready=1
    break
  fi
  sleep 1
done
if [ "$mongo_ready" -ne 1 ]; then
  echo "MongoDB did not become ready" >&2
  exit 1
fi

# Seed as root so the runtime jaeger account cannot read the private Flag file.
NODE_PATH=/home/jaeger/ShoppyApp/app/node_modules \
  MONGO_URL=mongodb://127.0.0.1:27017/shoppy \
  MONGO_DB=shoppy \
  MANIFEST_FILE=/opt/shoppy/flags/manifest.json \
  RELEASE_DIR=/opt/shoppy/flags/releases \
  node /home/jaeger/ShoppyApp/scripts/seed.js

nginx

runuser -u jaeger -- env \
  PORT=3000 \
  MONGO_URL=mongodb://127.0.0.1:27017/shoppy \
  MONGO_DB=shoppy \
  PUBLIC_DIR=/home/jaeger/ShoppyApp/public \
  EXPORTS_DIR=/var/lib/shoppy/exports \
  node /home/jaeger/ShoppyApp/app/server.js >> /var/log/shoppy-app.log 2>&1 &
APP_PID=$!

shutdown_services() {
  nginx -s quit >/dev/null 2>&1 || true
  kill -TERM "$APP_PID" 2>/dev/null || true
  wait "$APP_PID" 2>/dev/null || true
  runuser -u mongodb -- mongod --shutdown --dbpath /var/lib/mongodb >/dev/null 2>&1 || true
}
trap shutdown_services TERM INT EXIT

for _ in $(seq 1 30); do
  if curl -fsS http://127.0.0.1/healthz >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$APP_PID" 2>/dev/null; then
    wait "$APP_PID"
    exit $?
  fi
  sleep 1
done
curl -fsS http://127.0.0.1/healthz >/dev/null
wait "$APP_PID"
