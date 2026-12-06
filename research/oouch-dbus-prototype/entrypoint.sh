#!/bin/sh
set -eu
mkdir -p /run/dbus /var/lib/oouch-dbus-prototype
chown root:root /var/lib/oouch-dbus-prototype
chmod 0755 /var/lib/oouch-dbus-prototype
dbus-daemon --system --fork --nopidfile --nosyslog
/usr/local/sbin/firewall-service &
service_pid=$!
trap 'kill "$service_pid" 2>/dev/null || true' TERM INT
for i in $(seq 1 50); do
  if busctl --system list | grep -q 'com.ttp.Firewall'; then break; fi
  sleep 0.1
done
wait "$service_pid"
