#!/usr/bin/env bash
set -euo pipefail

container="${1:-pandora-ci}"

echo '[1/7] public landing page'
docker exec "$container" curl -fsS http://127.0.0.1/ | grep -F 'Know what is happening across your network.'

echo '[2/7] Pandora internal virtual host is reachable from loopback'
docker exec "$container" curl -fsS -H 'Host: pandora.panda.htb' http://127.0.0.1/pandora_console/ >/dev/null

echo '[3/7] internal vhost is not exposed through the public destination address'
status="$(curl -sS -o /tmp/pandora-external.html -w '%{http_code}' -H 'Host: pandora.panda.htb' http://127.0.0.1:18080/pandora_console/)"
test "$status" = 404

echo '[4/7] real Pandora FMS database and seeded monitoring records'
docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tagente" | grep -E '^[3-9][0-9]*$'
docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tagente_modulo" | grep -E '^[6-9][0-9]*$'

echo '[5/7] SNMP exposes the real process table and host_check runtime arguments'
docker exec "$container" snmpwalk -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -F host_check

echo '[6/7] actual Pandora server and Apache mpm-itk are active'
docker exec "$container" pgrep -f '[p]andora_server' >/dev/null
docker exec "$container" apache2ctl -M 2>/dev/null | grep -F mpm_itk
docker exec "$container" curl -fsS -H 'Host: pandora.panda.htb' http://127.0.0.1/pandora_console/ >/dev/null
docker exec "$container" ps -eo user,args | grep '[a]pache2' | grep -q matt

echo '[7/7] public contact workflow accepts valid requests'
code="$(curl -sS -o /tmp/pandora-contact.html -w '%{http_code}' -X POST http://127.0.0.1:18080/contact.php -d 'name=CI+Test&email=ci%40example.test&message=Normal+contact+workflow')"
test "$code" = 200
grep -F 'Your message has been received' /tmp/pandora-contact.html
