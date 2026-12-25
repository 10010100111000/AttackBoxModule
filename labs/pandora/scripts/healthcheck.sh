#!/bin/sh
set -eu
MYSQL_PWD="$(cat /etc/pandora/mysql-root-password)" mysqladmin --protocol=socket -uroot ping --silent >/dev/null
PUBLIC_IP=$(ip -4 -o addr show dev eth0 | awk '{split($4, address, "/"); print address[1]}')
test -n "$PUBLIC_IP"
public_html=$(curl -fsS -H 'Host: panda.ttp' "http://${PUBLIC_IP}/")
printf '%s' "$public_html" | grep -F '<title>PLAY by Panda.TTP | Network Monitoring</title>' >/dev/null
console_headers=$(curl -sSI -H 'Host: pandora.panda.ttp' http://127.0.0.1/)
printf '%s' "$console_headers" | grep -iE '^Location: .*\/pandora_console/' >/dev/null
console_html=$(curl -fsSL -H 'Host: pandora.panda.ttp' http://127.0.0.1/)
printf '%s' "$console_html" | grep -F 'name="nick"' >/dev/null
! printf '%s' "$console_html" | grep -F 'Database error' >/dev/null
pgrep -f '[p]andora_server' >/dev/null
snmpget -v2c -c public -t 2 -r 1 -On 127.0.0.1 .1.3.6.1.2.1.1.1.0 >/dev/null
snmpwalk -v2c -c public -t 2 -r 1 -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.2 | grep -q host_check
snmpwalk -v2c -c public -t 2 -r 1 -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -q -- '-u daniel'
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
