#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/sshd /root/.pyload/settings /var/log/pc

# Initialize SimpleApp SQLite database idempotently
python3 /opt/app/init_db.py

# Ensure OpenSSH host keys exist and start SSH (TCP 22)
if [ ! -f /etc/ssh/ssh_host_rsa_key ]; then
    ssh-keygen -A >/dev/null 2>&1
fi
/usr/sbin/sshd

# Start pyLoad as root bound to loopback (TCP 8000 / 9666)
pyload --userdir /root/.pyload >/var/log/pc/pyload.log 2>&1 &

# Start SimpleApp gRPC service in foreground (TCP 50051)
exec python3 /opt/app/app.py
