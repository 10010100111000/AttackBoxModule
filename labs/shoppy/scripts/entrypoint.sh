#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR=/home/jaeger/ShoppyApp/app
SCRIPT_DIR=/home/jaeger/ShoppyApp/scripts
MONGO_URL=${MONGO_URL:-mongodb://127.0.0.1:27017/shoppy}
MONGO_DB=${MONGO_DB:-shoppy}
EXPORTS_DIR=${EXPORTS_DIR:-/var/lib/shoppy/exports}

mkdir -p /var/lib/mongodb /var/log/mongodb
install -d -o jaeger -g jaeger -m 0700 "$EXPORTS_DIR"
chown -R mongodb:mongodb /var/lib/mongodb /var/log/mongodb

if ! pgrep -x mongod >/dev/null 2>&1; then
  runuser -u mongodb -- mongod \
    --bind_ip 127.0.0.1 \
    --port 27017 \
    --dbpath /var/lib/mongodb \
    --logpath /var/log/mongodb/mongod.log \
    --fork
fi

mongo_ready=0
for _ in $(seq 1 40); do
  if runuser -u jaeger -- env \
      NODE_PATH="$APP_DIR/node_modules" \
      MONGO_URL="$MONGO_URL" \
      MONGO_DB="$MONGO_DB" \
      node -e "const m=require('mongoose');m.connect(process.env.MONGO_URL,{dbName:process.env.MONGO_DB,serverSelectionTimeoutMS:1000}).then(()=>m.disconnect()).then(()=>process.exit(0)).catch(()=>process.exit(1))" \
      >/dev/null 2>&1; then
    mongo_ready=1
    break
  fi
  sleep 1
done
if [ "$mongo_ready" -ne 1 ]; then
  echo "MongoDB did not become ready" >&2
  exit 1
fi

NODE_PATH="$APP_DIR/node_modules" \
MONGO_URL="$MONGO_URL" \
MONGO_DB="$MONGO_DB" \
MANIFEST_FILE=/opt/shoppy/flags/manifest.json \
RELEASE_DIR=/opt/shoppy/flags/releases \
node "$SCRIPT_DIR/seed.js"

runuser -u jaeger -- env \
  PORT=3000 \
  MONGO_URL="$MONGO_URL" \
  MONGO_DB="$MONGO_DB" \
  SESSION_SECRET="${SESSION_SECRET:-$(node -e "process.stdout.write(require('crypto').randomBytes(32).toString('hex'))")}" \
  PUBLIC_DIR=/home/jaeger/ShoppyApp/public \
  EXPORTS_DIR="$EXPORTS_DIR" \
  node "$APP_DIR/server.js" &
APP_PID=$!

nginx -g 'daemon off;' &
NGINX_PID=$!

shutdown() {
  set +e
  kill -TERM "$APP_PID" "$NGINX_PID" 2>/dev/null
  wait "$APP_PID" 2>/dev/null
  wait "$NGINX_PID" 2>/dev/null
  mongod --shutdown --dbpath /var/lib/mongodb >/dev/null 2>&1
}
trap shutdown EXIT INT TERM

wait -n "$APP_PID" "$NGINX_PID"
