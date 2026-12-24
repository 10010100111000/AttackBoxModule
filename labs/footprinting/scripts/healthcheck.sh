#!/bin/sh
set -eu
status="$(supervisorctl -c /etc/supervisor/conf.d/footprinting.conf status)"
if ! pgrep -x ipmi_sim >/dev/null; then
  echo "IPMI simulator process is not running." >&2
  exit 1
fi
printf '%s\n' "$status" | grep -c ' RUNNING ' | grep -qx '11'
test -s /etc/bind/zones/db.northstar.ttp
rpcinfo -p 127.0.0.1 | grep -Eq '100003[[:space:]]+3[[:space:]]+tcp[[:space:]]+2049'
rpcinfo -p 127.0.0.1 | grep -Eq '100005[[:space:]]+3[[:space:]]+tcp[[:space:]]+2049'
rpcinfo -p 127.0.0.1 | grep -Eq '100003[[:space:]]+3[[:space:]]+udp[[:space:]]+2049'
rpcinfo -p 127.0.0.1 | grep -Eq '100005[[:space:]]+3[[:space:]]+udp[[:space:]]+2049'
grep -q 'TTP{footprinting_dns_' /etc/bind/zones/db.northstar.ttp
if ! ipmi_info="$(timeout 8s ipmitool -N 2 -R 0 -I lanplus -C 3 -H 127.0.0.1 -U admin -P trinity mc info 2>&1)"; then
  printf 'IPMI LAN health probe failed: %s\n' "$ipmi_info" >&2
  exit 1
fi
if ! printf '%s\n' "$ipmi_info" | grep -Eq 'IPMI Version[[:space:]]*:[[:space:]]*2\.0'; then
  printf 'IPMI LAN probe returned unexpected mc info: %s\n' "$ipmi_info" >&2
  exit 1
fi
