#!/usr/bin/env bash
set -euo pipefail
container="${1:-pandora-ci}"
echo '[1/6] public landing page'
docker exec "$container" curl -fsS http://127.0.0.1/ | grep -F 'Infrastructure visibility, in one place.'
echo '[2/6] Pandora FMS internal virtual host is reachable from loopback'
docker exec "$container" curl -fsS -H 'Host: pandora.panda.htb' http://127.0.0.1/pandora_console/ >/dev/null
echo '[3/6] internal vhost is not exposed through the public destination address'
status="$(curl -sS -o /tmp/pandora-external.html -w '%{http_code}' -H 'Host: pandora.panda.htb' http://127.0.0.1:18080/pandora_console/)"
test "$status" = 404
echo '[4/6] real Pandora FMS database and seeded monitoring records'
docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tagente" | grep -E '^[3-9][0-9]*$'
docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tagente_modulo" | grep -E '^[6-9][0-9]*
echo '[5/6] SNMP exposes the real process table and host_check runtime arguments'
docker exec "$container" snmpwalk -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -F host_check
echo '[6/6] actual Pandora server and Apache mpm-itk are active'
docker exec "$container" pgrep -f '[p]andora_server' >/dev/null
docker exec "$container" apache2ctl -M 2>/dev/null | grep -F mpm_itk
docker exec "$container" ps -eo user,args | grep '[a]pache2' | grep -q matt

docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tevento WHERE evento LIKE '%TTP{pandora_console_event_6d3a91b8e4c2750f}%'" | grep -Fx 1
echo '[5/6] SNMP exposes the real process table and host_check runtime arguments'
docker exec "$container" snmpwalk -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -F host_check
echo '[6/6] actual Pandora server and Apache mpm-itk are active'
docker exec "$container" pgrep -f '[p]andora_server' >/dev/null
docker exec "$container" apache2ctl -M 2>/dev/null | grep -F mpm_itk
docker exec "$container" ps -eo user,args | grep '[a]pache2' | grep -q matt
