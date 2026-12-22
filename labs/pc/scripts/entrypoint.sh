#!/usr/bin/env bash
set -Eeuo pipefail

mkdir -p /run/sshd /root/.pyload/settings /var/log/pc
python3 /opt/app/init_db.py

if [ ! -f /etc/ssh/ssh_host_rsa_key ]; then
    ssh-keygen -A >/dev/null 2>&1
fi

# Keep every long-running service in the foreground so PID 1 can supervise
# its lifecycle and Docker stop/restart cannot leave pyLoad runtime state behind.
/usr/sbin/sshd -D &
SSHD_PID=$!
pyload --userdir /root/.pyload >/var/log/pc/pyload.log 2>&1 &
PYLOAD_PID=$!
python3 /opt/app/app.py &
APP_PID=$!

shutdown() {
    local status="\${1:-0}"
    trap - TERM INT

    kill -TERM "$APP_PID" "$SSHD_PID" 2>/dev/null || true
    # pyLoad is a Python process; SIGINT follows its normal interactive shutdown path.
    kill -INT "$PYLOAD_PID" 2>/dev/null || true

    for _ in $(seq 1 10); do
        local alive=0
        kill -0 "$APP_PID" 2>/dev/null && alive=1
        kill -0 "$SSHD_PID" 2>/dev/null && alive=1
        kill -0 "$PYLOAD_PID" 2>/dev/null && alive=1
        [ "$alive" -eq 0 ] && break
        sleep 1
    done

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
