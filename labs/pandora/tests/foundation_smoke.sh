#!/usr/bin/env bash
set -euo pipefail
container="${1:-pandora-ci}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo '[1/8] public landing page'
docker exec "$container" curl -fsS http://127.0.0.1/ | grep -F 'Infrastructure visibility, in one place.'

echo '[2/8] Pandora FMS internal virtual host is reachable from loopback'
docker exec "$container" curl -fsS -H 'Host: pandora.panda.htb' http://127.0.0.1/pandora_console/ >/dev/null

echo '[3/8] internal vhost is not exposed through the public destination address'
status="$(curl -sS -o /tmp/pandora-external.html -w '%{http_code}' -H 'Host: pandora.panda.htb' http://127.0.0.1:18080/pandora_console/)"
test "$status" = 404

echo '[4/8] real Pandora FMS database, seeded monitoring records and Web Flag event'
docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tagente" | grep -E '^[3-9][0-9]*$'
docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tagente_modulo" | grep -E '^[6-9][0-9]*$'
docker exec "$container" mysql --protocol=socket -uroot -Nse "SELECT COUNT(*) FROM pandora.tevento WHERE evento LIKE '%TTP{pandora_console_event_6d3a91b8e4c2750f}%'" | grep -Fx 1

echo '[5/8] SNMP exposes the real process table and host_check runtime arguments'
docker exec "$container" snmpwalk -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -F host_check

echo '[6/8] Pandora server and Apache mpm-itk are active'
docker exec "$container" pgrep -f '[p]andora_server' >/dev/null
docker exec "$container" apache2ctl -M 2>/dev/null | grep -F mpm_itk
docker exec "$container" ps -eo user,args | grep '[a]pache2' | grep -q matt

echo '[7/8] mpm-itk web execution cannot use the SUID bit'
docker exec "$container" rm -f /root/.backup/pandora-backup.tar.gz
docker exec -i "$container" sh -c 'cat > /var/www/pandora/pandora_console/ci-mpm-itk.php' <<'"'"'PHP'"'"'
<?php
header('Content-Type: text/plain');
echo 'request uid=' . trim(shell_exec('id -u')) . "\n";
$output = [];
$status = 0;
exec('/usr/bin/pandora_backup 2>&1', $output, $status);
echo implode("\n", $output) . "\nexit=" . $status . "\n";
PHP
docker exec "$container" curl -fsS -H 'Host: pandora.panda.htb' http://127.0.0.1/pandora_console/ci-mpm-itk.php > "$tmp/web-output"
grep -F 'request uid=1000' "$tmp/web-output"
grep -F 'uid=1000 euid=1000' "$tmp/web-output"
! docker exec "$container" test -e /root/.backup/pandora-backup.tar.gz
docker exec "$container" rm -f /var/www/pandora/pandora_console/ci-mpm-itk.php

echo '[8/8] the same SUID helper elevates from a normal SSH session'
ssh-keygen -q -t ed25519 -N '' -f "$tmp/pandora-ci-key"
docker cp "$tmp/pandora-ci-key.pub" "$container:/tmp/pandora-ci-key.pub"
docker exec "$container" sh -lc 'cat /tmp/pandora-ci-key.pub >> /home/matt/.ssh/authorized_keys && chown matt:matt /home/matt/.ssh/authorized_keys && chmod 0600 /home/matt/.ssh/authorized_keys'
ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -i "$tmp/pandora-ci-key" -p 12222 matt@127.0.0.1 /usr/bin/pandora_backup > "$tmp/ssh-output"
grep -F 'uid=1000 euid=0' "$tmp/ssh-output"
test "$(docker exec "$container" stat -c '%U:%G' /root/.backup/pandora-backup.tar.gz)" = 'root:root'
