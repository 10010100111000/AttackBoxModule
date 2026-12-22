#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/sshd /root/.pyload/settings /var/log/pc
python3 /opt/app/init_db.py

if [ ! -f /etc/ssh/ssh_host_rsa_key ]; then
    ssh-keygen -A >/dev/null 2>&1
fi
/usr/sbin/sshd

# pyLoad keeps runtime state in its user directory. Remove only stale PID/lock
# files left by an unclean container stop before starting the service again.
find /root/.pyload -maxdepth 2 -type f \( -name '*.pid' -o -name '*.lock' \) -delete

pyload --userdir /root/.pyload >/var/log/pc/pyload.log 2>&1 &
PYLOAD_PID=$!
python3 /opt/app/app.py &
APP_PID=$!

shutdown_children() {
    kill -TERM "$APP_PID" "$PYLOAD_PID" 2>/dev/null || true
}
trap shutdown_children TERM INT

set +e
wait -n "$PYLOAD_PID" "$APP_PID"
status=$?
set -e
shutdown_children
wait "$APP_PID" 2>/dev/null || true
wait "$PYLOAD_PID" 2>/dev/null || true
exit "$status"
