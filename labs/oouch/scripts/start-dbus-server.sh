#!/bin/sh
set -eu

# Do not launch the privileged service until the private system bus has
# created its socket and completed the org.freedesktop.DBus handshake.
ready=0
for attempt in $(seq 1 100); do
    if dbus-send --system --print-reply --dest=org.freedesktop.DBus \
        /org/freedesktop/DBus org.freedesktop.DBus.ListNames >/dev/null 2>&1; then
        ready=1
        break
    fi
    sleep 0.1
done

if [ "$ready" -ne 1 ]; then
    echo "private system D-Bus did not become ready" >&2
    exit 1
fi

exec /usr/local/sbin/oouch-dbus-server
