#!/usr/bin/env bash
set -euo pipefail
mkdir -p /run/sshd
ssh-keygen -A
if [ -x /etc/init.d/omid ]; then
    /etc/init.d/omid start
elif [ -x /opt/omi/bin/service_control ]; then
    /opt/omi/bin/service_control start
else
    echo "OMI service control entrypoint was not installed" >&2
    exit 1
fi
python3 - <<'PY'
import socket, sys, time
for port in (5985, 5986):
    ready = False
    for _ in range(60):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                ready = True
                break
        except OSError:
            time.sleep(0.5)
    if not ready:
        print("OMI did not open port {}".format(port), file=sys.stderr)
        sys.exit(1)
PY
cd /opt/app
runuser -u htb -- env HOME=/home/htb PYTHONPATH=/opt/app python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --loop asyncio &
/usr/sbin/sshd -D -e &
nginx -g 'daemon off;' &
wait -n
