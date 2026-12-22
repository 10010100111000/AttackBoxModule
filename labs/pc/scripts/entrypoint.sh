#!/usr/bin/env bash
set -Eeuo pipefail

mkdir -p /run/sshd /root/.pyload/settings
python3 /opt/app/init_db.py

# pyLoad's default PID file lives under /tmp/pyLoad, which persists across
# docker restart. Pin it to /run and remove the stale marker before each start.
rm -f /run/pc-pyload.pid

if [ ! -f /etc/ssh/ssh_host_rsa_key ]; then
    ssh-keygen -A >/dev/null 2>&1
fi

# Keep every long-running service in the foreground so PID 1 can supervise
# its lifecycle and Docker stop/restart is deterministic.
/usr/sbin/sshd -D &
SSHD_PID=$!
pyload --userdir /root/.pyload --pidfile /run/pc-pyload.pid &
PYLOAD_PID=$!
python3 /opt/app/app.py &
APP_PID=$!

shutdown() {
    local status="${1:-0}"
    trap - TERM INT

    # Use SIGTERM for pyLoad: SIGINT can trigger its own in-process restart path.
    kill -TERM "$APP_PID" "$SSHD_PID" "$PYLOAD_PID" 2>/dev/null || true
    sleep 5

    kill -KILL "$APP_PID" "$SSHD_PID" "$PYLOAD_PID" 2>/dev/null || true
    wait "$APP_PID" 2>/dev/null || true
    wait "$SSHD_PID" 2>/dev/null || true
    wait "$PYLOAD_PID" 2>/dev/null || true
    exit "$status"
}

trap 'shutdown 0' TERM INT

while true; do
    set +e
    wait -n "$APP_PID" "$SSHD_PID" "$PYLOAD_PID"
    status=$?
    set -e

    if ! kill -0 "$APP_PID" 2>/dev/null || ! kill -0 "$SSHD_PID" 2>/dev/null || ! kill -0 "$PYLOAD_PID" 2>/dev/null; then
        shutdown "$status"
    fi
done
