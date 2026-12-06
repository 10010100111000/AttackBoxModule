#!/bin/sh
set -eu
test -S /run/dbus/system_bus_socket
pgrep -a dbus-daemon
pgrep -a oouch-dbus-service
test "$(stat -c %u /var/lib/oouch-dbus-prototype)" = "0"
echo "PASS: private system bus and root-owned Oouch-compatible service are running"
