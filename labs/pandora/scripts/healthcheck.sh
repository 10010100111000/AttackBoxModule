#!/bin/sh
set -eu
mysqladmin --protocol=socket -uroot ping --silent >/dev/null
curl -fsS http://127.0.0.1/ >/dev/null
curl -fsS -H 'Host: pandora.panda.htb' http://127.0.0.1/pandora_console/ >/dev/null
pgrep -f '[p]andora_server' >/dev/null
snmpget -v2c -c public -t 2 -r 1 -On 127.0.0.1 .1.3.6.1.2.1.1.1.0 >/dev/null
snmpwalk -v2c -c public -t 2 -r 1 -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -q host_check
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
