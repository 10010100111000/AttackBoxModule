#!/bin/bash
set -euo pipefail

install -d -m 0700 -o root -g root /root/.ssh
install -d -m 0700 -o rosa -g rosa /home/rosa/.ssh
install -o root -g app -m 0440 /run/chemistry-secrets/web.txt /home/app/web.txt
install -o root -g rosa -m 0640 /run/chemistry-secrets/user.txt /home/rosa/user.txt
install -o root -g root -m 0600 /run/chemistry-secrets/root.txt /root/root.txt

# The upstream host blocks the app service account from directly connecting
# to the root-owned loopback monitor. Keep the owner-based rule when the
# container is started with the narrowly scoped NET_ADMIN capability.
if iptables -A OUTPUT -p tcp -m owner --uid-owner 1001 --dport 8080 -j REJECT --reject-with icmp-port-unreachable 2>/dev/null; then
  echo "Chemistry egress boundary installed for app -> 127.0.0.1:8080"
else
  echo "WARNING: NET_ADMIN unavailable; app-to-monitor owner firewall rule was not installed" >&2
fi

ssh-keygen -A
if [ ! -s /root/.ssh/id_rsa ]; then
  ssh-keygen -q -t rsa -b 3072 -N "" -f /root/.ssh/id_rsa
fi
cp /root/.ssh/id_rsa.pub /root/.ssh/authorized_keys
chmod 0600 /root/.ssh/id_rsa /root/.ssh/authorized_keys
chown -R root:root /root/.ssh
mkdir -p /run/sshd

cd /opt/monitoring_site
python /opt/monitoring_site/app.py &
MONITOR_PID=$!
runuser -u app -- sh -c "cd /home/app && exec env HOME=/home/app python /home/app/app.py" &
APP_PID=$!
/usr/sbin/sshd -D -e &
SSHD_PID=$!

shutdown() {
  kill "$APP_PID" "$MONITOR_PID" "$SSHD_PID" 2>/dev/null || true
}
trap shutdown EXIT TERM INT

wait -n "$APP_PID" "$MONITOR_PID" "$SSHD_PID"
status=$?
shutdown
exit "$status"
