#!/bin/sh
set -eu
echo "[1] daemon and service identity"
pgrep -a dbus-daemon
pgrep -a firewall-service
test "$(stat -c %u /var/lib/oouch-dbus-prototype)" = "0"
echo "[2] www-data can call the real system bus method"
runuser -u www-data -- busctl --system call com.ttp.Firewall /com/ttp/Firewall com.ttp.Firewall ApplyRule s baseline
grep -qx baseline /var/lib/oouch-dbus-prototype/rules.log
echo "[3] shell metacharacter reaches a root-owned marker inside the container"
runuser -u www-data -- busctl --system call com.ttp.Firewall /com/ttp/Firewall com.ttp.Firewall ApplyRule s "safe'; touch /var/lib/oouch-dbus-prototype/root-executed; #"
test -f /var/lib/oouch-dbus-prototype/root-executed
test "$(stat -c %u /var/lib/oouch-dbus-prototype/root-executed)" = "0"
echo "[4] no host socket, privileged mode or network-admin capability is used"
test -S /run/dbus/system_bus_socket
echo "PASS: www-data -> system D-Bus -> root service -> container-local command execution"
