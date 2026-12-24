#!/bin/sh
set -eu
echo "Starting OpenIPMI BMC simulator on UDP/623."
exec /usr/bin/ipmi_sim -c /etc/footprinting/ipmi/lan.conf -f /etc/footprinting/ipmi/system.emu -s /var/lib/footprinting/ipmi-state -n
