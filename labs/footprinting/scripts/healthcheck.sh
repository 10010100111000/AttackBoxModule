#!/bin/sh
set -eu
status="$(supervisorctl -c /etc/supervisor/conf.d/footprinting.conf status)"
printf '%s\n' "$status" | grep -c ' RUNNING ' | grep -qx '15'
test -s /etc/bind/zones/db.northstar.ttp
grep -q 'TTP{footprinting_dns_' /etc/bind/zones/db.northstar.ttp
