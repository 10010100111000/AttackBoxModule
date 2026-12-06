#!/bin/sh
set -eu
mkdir -p /run/dbus
# Use Debian's standard system-bus policy and built-in methods. Remove only
# the messagebus UID drop so the private bus can run with all capabilities
# dropped inside the isolated target container.
sed '/messagebus/d' /usr/share/dbus-1/system.conf > /etc/dbus-1/oouch-system.conf
exec dbus-daemon --config-file=/etc/dbus-1/oouch-system.conf --nofork --nopidfile --nosyslog
