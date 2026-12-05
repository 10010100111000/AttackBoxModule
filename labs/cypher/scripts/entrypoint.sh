#!/usr/bin/env bash
set -Eeuo pipefail

# Neo4j's Log4j hostName converter calls InetAddress.getLocalHost().
# The platform smoke runner starts images with --network none, where Docker's
# generated container hostname may not resolve. Add a loopback hosts entry
# before Neo4j starts so the real database can initialize without DNS.
container_hostname="$(hostname 2>/dev/null || true)"
if [[ -n "$container_hostname" ]] && ! getent hosts "$container_hostname" >/dev/null 2>&1; then
    printf '127.0.1.1 %s\n' "$container_hostname" >> /etc/hosts
fi

set -a
source /etc/graphasm/app.env
set +a

mkdir -p /run/sshd /run/nginx /var/log/neo4j /var/lib/neo4j/data
chown -R neo4j:neo4j /var/lib/neo4j /var/log/neo4j

if [[ ! -f /var/lib/neo4j/data/dbms/auth ]]; then
  runuser -u neo4j -- env NEO4J_HOME="$NEO4J_HOME" NEO4J_CONF="$NEO4J_CONF" \
    "$NEO4J_HOME/bin/neo4j-admin" dbms set-initial-password "$NEO4J_PASSWORD"
fi

runuser -u neo4j -- env NEO4J_HOME="$NEO4J_HOME" NEO4J_CONF="$NEO4J_CONF" \
  "$NEO4J_HOME/bin/neo4j" console > /var/log/neo4j/console.log 2>&1 &
NEO4J_PID=$!

cleanup() {
  status=$?
  for pid in "${API_PID:-}" "${NGINX_PID:-}" "${SSHD_PID:-}" "$NEO4J_PID"; do
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; fi
  done
  wait 2>/dev/null || true
  exit "$status"
}
trap cleanup EXIT INT TERM

ready=0
for attempt in $(seq 1 90); do
  if ! kill -0 "$NEO4J_PID" 2>/dev/null; then
    cat /var/log/neo4j/console.log
    echo "Neo4j exited before becoming ready" >&2
    exit 1
  fi
  if "$NEO4J_HOME/bin/cypher-shell" --address bolt://127.0.0.1:7687 \
       --username "$NEO4J_USER" --password "$NEO4J_PASSWORD" "RETURN 1" \
       >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 2
done
if [[ "$ready" != 1 ]]; then
  cat /var/log/neo4j/console.log
  echo "Neo4j did not become ready" >&2
  exit 1
fi

/opt/graphasm/venv/bin/python /opt/graphasm/scripts/seed.py

ssh-keygen -A
/usr/sbin/sshd -D -e &
SSHD_PID=$!
nginx -g 'daemon off;' &
NGINX_PID=$!

runuser -u graphapp -- env \
  NEO4J_URI="$NEO4J_URI" \
  NEO4J_USER="$NEO4J_USER" \
  NEO4J_PASSWORD="$NEO4J_PASSWORD" \
  SESSION_SECRET="$SESSION_SECRET" \
  WEB_FLAG_FILE="$WEB_FLAG_FILE" \
  /opt/graphasm/venv/bin/uvicorn main:app --app-dir /opt/graphasm/app \
    --host 127.0.0.1 --port 8000 --workers 1 &
API_PID=$!

wait -n "$NEO4J_PID" "$SSHD_PID" "$NGINX_PID" "$API_PID"
