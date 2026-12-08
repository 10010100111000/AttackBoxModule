#!/bin/bash
set -euo pipefail

mkdir -p /run/sshd /run/overgraph /var/lib/overgraph/mongo \
  /var/lib/overgraph/uploads /var/lib/overgraph/processed \
  /var/log/overgraph /home/user/.ssh
chown -R overgraph-web:overgraph-web /var/lib/overgraph/mongo /var/lib/overgraph/uploads /var/lib/overgraph/processed /var/log/overgraph
chown root:overgraph-bot /run/overgraph
chmod 0770 /run/overgraph
rm -f /run/overgraph/bot.ready

if [ ! -s /var/lib/overgraph/admin-token ]; then
  openssl rand -hex 24 > /var/lib/overgraph/admin-token
  chown root:overgraph-web /var/lib/overgraph/admin-token
  chmod 0440 /var/lib/overgraph/admin-token
fi
if [ ! -s /var/lib/overgraph/jwt-secret ]; then
  openssl rand -hex 32 > /var/lib/overgraph/jwt-secret
  chown root:overgraph-web /var/lib/overgraph/jwt-secret
  chmod 0440 /var/lib/overgraph/jwt-secret
fi
if [ ! -s /var/lib/overgraph/admin-session-secret ]; then
  openssl rand -hex 32 > /var/lib/overgraph/admin-session-secret
  chown root:overgraph-web /var/lib/overgraph/admin-session-secret
  chmod 0440 /var/lib/overgraph/admin-session-secret
fi
if [ ! -s /var/lib/overgraph/admin-password ]; then
  openssl rand -hex 18 > /var/lib/overgraph/admin-password
  chown root:overgraph-bot /var/lib/overgraph/admin-password
  chmod 0440 /var/lib/overgraph/admin-password
fi
if runuser -u overgraph-web -- test -r /var/lib/overgraph/admin-password; then
  echo 'Web identity must not read the administrator password seed' >&2
  exit 1
fi
runuser -u overgraph-bot -- test -r /var/lib/overgraph/admin-password

# OpenSSH rejects shadow-locked accounts even when public-key authentication is enabled.
# Give the lab user an unguessable password hash; sshd keeps password login disabled.
user_password_hash="$(openssl rand -hex 32 | openssl passwd -6 -stdin)"
usermod --password "$user_password_hash" user
unset user_password_hash
if [ "$(passwd -S user | awk '{print $2}')" = "L" ]; then
  echo 'SSH user account must not remain locked' >&2
  exit 1
fi

if [ ! -s /home/user/.ssh/id_rsa ]; then
  ssh-keygen -q -t ed25519 -N "" -f /home/user/.ssh/id_rsa
  cp /home/user/.ssh/id_rsa.pub /home/user/.ssh/authorized_keys
fi
chown user:overgraph-web /home/user/.ssh
chmod 0750 /home/user/.ssh
chown user:overgraph-web /home/user/.ssh/id_rsa
chmod 0640 /home/user/.ssh/id_rsa
chown user:user /home/user/.ssh/id_rsa.pub /home/user/.ssh/authorized_keys
chmod 0644 /home/user/.ssh/id_rsa.pub
chmod 0600 /home/user/.ssh/authorized_keys
chown user:user /home/user/user.txt
chmod 0600 /home/user/user.txt
chmod 0600 /root/root.txt
ssh-keygen -A

if ! grep -q 'graph.trytopwn.test' /etc/hosts; then
  printf '%s\n' '127.0.0.1 graph.trytopwn.test internal.graph.trytopwn.test internal-api.graph.trytopwn.test' >> /etc/hosts
fi

mongo_pid=""
web_pid=""
nginx_pid=""
sshd_pid=""
socat_pid=""
bot_pid=""

cleanup() {
  for pid in "$bot_pid" "$socat_pid" "$sshd_pid" "$nginx_pid" "$web_pid" "$mongo_pid"; do
    if [ -n "$pid" ]; then kill -TERM "$pid" 2>/dev/null || true; fi
  done
  wait 2>/dev/null || true
}
trap cleanup TERM INT EXIT

runuser -u overgraph-web -- /usr/local/bin/mongod \
  --bind_ip 127.0.0.1 --port 27017 \
  --dbpath /var/lib/overgraph/mongo \
  --wiredTigerCacheSizeGB 0.25 \
  --logpath /var/log/overgraph/mongod.log &
mongo_pid=$!

ready=0
for attempt in $(seq 1 90); do
  if runuser -u overgraph-web -- node -e '
    const {MongoClient}=require("mongodb");
    (async()=>{const c=new MongoClient("mongodb://127.0.0.1:27017/overgraph",{serverSelectionTimeoutMS:800});try{await c.connect();await c.db().admin().ping();process.exit(0)}catch(e){process.exit(1)}finally{await c.close().catch(()=>{})}})();
  ' >/dev/null 2>&1; then
    ready=1
    break
  fi
  if ! kill -0 "$mongo_pid" 2>/dev/null; then
    cat /var/log/overgraph/mongod.log >&2 || true
    exit 1
  fi
  sleep 1
done
if [ "$ready" -ne 1 ]; then
  cat /var/log/overgraph/mongod.log >&2 || true
  echo "MongoDB did not become ready" >&2
  exit 1
fi

env \
  OVERGRAPH_MONGO_URL=mongodb://127.0.0.1:27017/overgraph \
  OVERGRAPH_ADMIN_TOKEN_FILE=/var/lib/overgraph/admin-token \
  OVERGRAPH_ADMIN_PASSWORD_FILE=/var/lib/overgraph/admin-password \
  OVERGRAPH_ACCOUNT_FLAG_FILE=/opt/overgraph/seeds/account.txt \
  node /opt/overgraph/seed.js

runuser -u overgraph-web -- env \
  NODE_ENV=production \
  OVERGRAPH_MONGO_URL=mongodb://127.0.0.1:27017/overgraph \
  OVERGRAPH_JWT_SECRET_FILE=/var/lib/overgraph/jwt-secret \
  OVERGRAPH_ADMIN_TOKEN_FILE=/var/lib/overgraph/admin-token \
  OVERGRAPH_ADMIN_SESSION_SECRET_FILE=/var/lib/overgraph/admin-session-secret \
  OVERGRAPH_UPLOAD_DIR=/var/lib/overgraph/uploads \
  OVERGRAPH_OUTPUT_DIR=/var/lib/overgraph/processed \
  OVERGRAPH_PORT=8080 \
  node /opt/overgraph/server.js &
web_pid=$!

/usr/sbin/sshd -D -e &
sshd_pid=$!

socat TCP-LISTEN:9851,bind=127.0.0.1,reuseaddr,fork EXEC:/usr/local/bin/Nreport/nreport,pty,stderr &
socat_pid=$!

nginx -g 'daemon off;' &
nginx_pid=$!

runuser -u overgraph-bot -- env \
  HOME=/home/overgraph-bot \
  CHROMIUM_PATH=/usr/bin/chromium \
  OVERGRAPH_ADMIN_EMAIL=larry@graph.trytopwn.test \
  OVERGRAPH_ADMIN_PASSWORD_FILE=/var/lib/overgraph/admin-password \
  OVERGRAPH_ADMIN_FLAG_FILE=/opt/overgraph/bot-seeds/admin_console.txt \
  OVERGRAPH_READY_FILE=/run/overgraph/bot.ready \
  node /opt/overgraph/bot.js &
bot_pid=$!

set +e
wait -n "$mongo_pid" "$web_pid" "$nginx_pid" "$sshd_pid" "$socat_pid" "$bot_pid"
status=$?
set -e
exit "$status"
