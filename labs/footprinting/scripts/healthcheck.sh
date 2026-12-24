#!/bin/sh
set -eu
status="$(supervisorctl -c /etc/supervisor/conf.d/footprinting.conf status)"
printf '%s\n' "$status" | grep -c ' RUNNING ' | grep -qx '11'
test -s /etc/bind/zones/db.northstar.ttp
rpcinfo -p 127.0.0.1 | grep -Eq '100003[[:space:]]+3[[:space:]]+tcp[[:space:]]+2049'
rpcinfo -p 127.0.0.1 | grep -Eq '100005[[:space:]]+3[[:space:]]+tcp[[:space:]]+2049'
rpcinfo -p 127.0.0.1 | grep -Eq '100003[[:space:]]+3[[:space:]]+udp[[:space:]]+2049'
rpcinfo -p 127.0.0.1 | grep -Eq '100005[[:space:]]+3[[:space:]]+udp[[:space:]]+2049'
grep -q 'TTP{footprinting_dns_' /etc/bind/zones/db.northstar.ttp
ipmi_info="$(ipmitool -N 2 -R 0 -I lanplus -C 3 -H 127.0.0.1 -U admin -P trinity mc info)"
printf '%s\n' "$ipmi_info" | grep -Fq 'IPMI Version : 2.0'
ipmi_cipher_zero="$(ipmitool -N 2 -R 0 -I lanplus -C 0 -H 127.0.0.1 -U admin -P deliberately-wrong mc info)"
printf '%s\n' "$ipmi_cipher_zero" | grep -Fq 'IPMI Version : 2.0'
