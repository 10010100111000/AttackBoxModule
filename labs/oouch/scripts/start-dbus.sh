#!/bin/sh
set -eu
mkdir -p /run/dbus
# Keep Debian's standard system-bus policy and service directories. The
# messagebus UID drop is removed because this private bus runs inside the
# target container with all capabilities dropped by the Lab runtime.
sed '/messagebus/d' /usr/share/dbus-1/system.conf > /etc/dbus-1/oouch-system.conf
exec /usr/bin/dbus-daemon --config-file=/etc/dbus-1/oouch-system.conf --nofork --nopidfile --nosyslog
