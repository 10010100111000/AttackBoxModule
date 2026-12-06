#!/bin/sh
set -eu
mkdir -p /run/dbus /var/lib/oouch-dbus-prototype
chown root:root /var/lib/oouch-dbus-prototype
chmod 0755 /var/lib/oouch-dbus-prototype

# Keep Debian's complete system-bus policy and built-in methods, but do not
# drop to messagebus: the disposable container runs with CAP_DROP=ALL.
dbus-daemon --config-file=/etc/dbus-1/oouch-system.conf --fork --nopidfile --nosyslog
/usr/local/sbin/oouch-dbus-service &
service_pid=$!
trap 'kill "$service_pid" 2>/dev/null || true' TERM INT

ready=0
for attempt in $(seq 1 50); do
    if dbus-send --system --print-reply --dest=org.freedesktop.DBus \
        /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null \
        | grep -q 'htb.oouch.Block'; then
        ready=1
        break
    fi
    sleep 0.1
done

if [ "$ready" -ne 1 ]; then
    echo "Oouch D-Bus service did not register" >&2
    exit 1
fi

wait "$service_pid"
