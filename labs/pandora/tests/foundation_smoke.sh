#!/usr/bin/env bash
set -euo pipefail
container="${1:-pandora-ci}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

mysql_root() {
  docker exec "$container" sh -lc 'MYSQL_PWD="$(cat /etc/pandora/mysql-root-password)" mysql --protocol=socket -uroot "$@"' sh "$@"
}

echo '[0/8] tini is PID 1 and owns the service process tree'
docker exec "$container" ps -o comm= -p 1 | tr -d ' ' | grep -Fx tini
docker exec "$container" tini --version | grep -F 'tini version 0.18.0'

echo '[1/8] public landing page'
public_html=$(curl -fsS -H 'Host: panda.ttp' http://127.0.0.1:18080/)
printf '%s' "$public_html" | grep -F '<title>PLAY by Panda.TTP | Network Monitoring</title>'
printf '%s' "$public_html" | grep -F 'Make your infrastructure easier to understand.'
printf '%s' "$public_html" | grep -F 'Platform selection'
printf '%s' "$public_html" | grep -F 'support@panda.ttp'
! printf '%s' "$public_html" | grep -F 'name="fullName"'

echo '[2/8] Pandora FMS internal virtual host is reachable from loopback'
internal_headers=$(docker exec "$container" curl -sSI -H 'Host: pandora.panda.ttp' http://127.0.0.1/)
printf '%s' "$internal_headers" | grep -iE '^Location: .*\/pandora_console/'
console_html=$(docker exec "$container" curl -fsSL -H 'Host: pandora.panda.ttp' http://127.0.0.1/)
printf '%s' "$console_html" | grep -F 'name="nick"'
docker exec "$container" test -s /var/www/pandora/pandora_console/include/config.php
docker exec "$container" test ! -e /var/www/pandora/pandora_console/install.php

echo '[3/8] internal vhost is not exposed through the public destination address'
status="$(curl -sS -o "$tmp/pandora-external.html" -w '%{http_code}' -H 'Host: pandora.panda.ttp' http://127.0.0.1:18080/pandora_console/)"
test "$status" = 404

echo '[4/8] real Pandora FMS database, seeded monitoring records and original event response'
echo 'PHP MySQL socket settings:'
docker exec "$container" sh -lc "php -i | grep -E '^(mysqli.default_socket|pdo_mysql.default_socket)' || true"
echo 'MySQL socket files:'
docker exec "$container" sh -lc "ls -l /run/mysqld/mysqld.sock /var/run/mysqld/mysqld.sock 2>&1 || true"
echo 'Pandora database account over Unix socket:'
docker exec "$container" sh -lc 'MYSQL_PWD="$(cat /etc/pandora/db-password)" mysql --protocol=socket -upandora -Nse "SELECT 1" pandora | grep -Fx 1'
echo 'Pandora database account over TCP:'
docker exec "$container" sh -lc 'MYSQL_PWD="$(cat /etc/pandora/db-password)" mysql --protocol=tcp -h127.0.0.1 -upandora -Nse "SELECT 1" pandora | grep -Fx 1'
echo 'PHP mysqli connection over Unix socket:'
docker exec "$container" php -r '$p=trim(file_get_contents("/etc/pandora/db-password")); $m=new mysqli("localhost","pandora",$p,"pandora"); if($m->connect_errno){fwrite(STDERR,"mysqli localhost: ".$m->connect_errno." ".$m->connect_error.PHP_EOL); exit(1);} echo "PASS: mysqli localhost\\n";'
if docker exec "$container" mysql --protocol=socket -uroot -Nse 'SELECT 1' >/dev/null 2>&1; then
  echo 'ERROR: MySQL root accepted an empty password' >&2
  exit 1
fi
mysql_root -Nse 'SELECT 1' | grep -Fx 1
! docker exec "$container" su -s /bin/sh -c 'test -r /etc/pandora/mysql-root-password' matt

echo 'PHP mysqli connection over TCP:'
docker exec "$container" php -r '$p=trim(file_get_contents("/etc/pandora/db-password")); $m=new mysqli("127.0.0.1","pandora",$p,"pandora"); if($m->connect_errno){fwrite(STDERR,"mysqli 127.0.0.1: ".$m->connect_errno." ".$m->connect_error.PHP_EOL); exit(1);} echo "PASS: mysqli 127.0.0.1\\n";'
test "$(mysql_root -Nse "SELECT COUNT(*) FROM pandora.tagente")" -ge 3
test "$(mysql_root -Nse "SELECT COUNT(*) FROM pandora.tagente_modulo")" -ge 6
mysql_root -Nse "SELECT COUNT(*) FROM pandora.tevento WHERE evento LIKE '%TTP{pandora_console_event_6d3a91b8e4c2750f}%'" | grep -Fx 1
mysql_root -Nse "SELECT COUNT(*) FROM pandora.tevent_response WHERE id=1 AND type='command'" | grep -Fx 1
mysql_root -Nse "SELECT value FROM pandora.tconfig WHERE token='auditdir'" | grep -Fx '/var/www/pandora/pandora_console'
mysql_root -Nse "SELECT value FROM pandora.tconfig WHERE token='initial_wizard'" | grep -Fx '1'
mysql_root -Nse "SELECT value FROM pandora.tconfig WHERE token='welcome_state'" | grep -Fx -- '-1'
# Match the original Cancel registration / Cancel newsletter states; these are explicit opt-outs, not successful registration.
mysql_root -Nse "SELECT value FROM pandora.tconfig WHERE token='autoupdate'" | grep -Fx '0'
mysql_root -Nse "SELECT value FROM pandora.tconfig WHERE token='pandora_uid'" | grep -Fx 'OFFLINE'
mysql_root -Nse "SELECT middlename FROM pandora.tusuario WHERE id_user='admin'" | grep -Fx -- '-1'
mysql_root -Nse "SELECT COUNT(*) FROM pandora.tusuario WHERE id_user='matt' AND is_admin=0 AND disabled=0 AND not_login=0" | grep -Fx 1
mysql_root -Nse "SELECT COUNT(*) FROM pandora.tusuario_perfil WHERE id_usuario='matt' AND id_perfil=2 AND id_grupo=0" | grep -Fx 1
mysql_root -Nse "SELECT COUNT(*) FROM pandora.tperfil WHERE id_perfil=2 AND agent_edit=0 AND event_edit=1 AND pandora_management=0" | grep -Fx 1
echo 'Original administrator remains an administrator but product default credentials are disabled'
mysql_root -Nse "SELECT COUNT(*) FROM pandora.tusuario WHERE id_user='admin' AND is_admin=1 AND disabled=0 AND not_login=0" | grep -Fx 1
admin_password_hash="$(mysql_root -Nse "SELECT password FROM pandora.tusuario WHERE id_user='admin'")"
default_admin_hash="$(printf 'pandora' | md5sum | awk '{print $1}')"
test -n "$admin_password_hash"
test "$admin_password_hash" != "$default_admin_hash"
test "$(docker exec "$container" stat -c '%U:%G %a' /etc/pandora/admin-password)" = 'root:root 600'
! docker exec "$container" su -s /bin/sh -c 'test -r /etc/pandora/admin-password' matt
# First initialization reconstructs the observed 53-row snapshot (31 Daniel,
# 21 NULL and one Matt). Real Pandora load_session.php deletes all rows whose
# data IS NULL when the session handler initializes. Console/API requests also
# create runtime rows, so assert persistent fixture identities, not the
# pre-startup snapshot size or the number of empty sessions.
session_total="$(mysql_root -Nse "SELECT COUNT(*) FROM pandora.tsessions_php")"
session_matt="$(mysql_root -Nse "SELECT COUNT(*) FROM pandora.tsessions_php WHERE HEX(data)='69645f7573756172696f7c733a343a226d617474223b616c6572745f6d73677c613a303a7b7d6e65775f636861747c623a303b'")"
session_daniel="$(mysql_root -Nse "SELECT COUNT(*) FROM pandora.tsessions_php WHERE HEX(data)='69645f7573756172696f7c733a363a2264616e69656c223b'")"
session_null="$(mysql_root -Nse "SELECT COUNT(*) FROM pandora.tsessions_php WHERE data IS NULL")"
printf 'PHP sessions after Pandora cleanup: total=%s Matt=%s Daniel=%s transient-NULL=%s\n' "$session_total" "$session_matt" "$session_daniel" "$session_null"
test "$session_total" -ge 32
test "$session_matt" -eq 1
test "$session_daniel" -ge 31
docker exec "$container" id matt | grep -F 'www-data'
docker exec "$container" stat -c '%U:%G %a' /var/spool/pandora/data_in | grep -Fx 'pandora:www-data 2770'
docker exec "$container" su -s /bin/sh -c 'test -r /var/spool/pandora/data_in' matt
docker exec "$container" stat -c '%U:%G %a' /usr/bin/pandora_backup | grep -Fx 'root:matt 4750'

echo '[5/8] Pandora host_check authenticates to the real all_agents API and saves Daniel inventory'
daniel_password="$(docker exec "$container" cat /etc/pandora/daniel-password)"
api_output="$(docker exec "$container" curl -fsS "http://127.0.0.1/pandora_console/include/api.php?op=get&op2=all_agents&return_type=csv&other_mode=url_encode_separator_%7C&user=daniel&pass=$daniel_password")"
for agent in pandora-core edge-router-01 db-prod-01; do
  printf '%s' "$api_output" | grep -F "$agent" >/dev/null
done
set +e
docker exec "$container" sh -lc 'password="$(cat /etc/pandora/daniel-password)"; exec setpriv --reuid=daniel --regid=daniel --init-groups env HOME=/home/daniel timeout 3s /usr/bin/host_check -u daniel -p "$password"' > "$tmp/host-check.out" 2>&1
host_check_status=$?
set -e
test "$host_check_status" -eq 124
grep -F 'PandoraFMS host check utility' "$tmp/host-check.out"
docker exec "$container" test -s /home/daniel/.host_check
for agent in pandora-core edge-router-01 db-prod-01; do
  docker exec "$container" grep -F "$agent" /home/daniel/.host_check >/dev/null
done
test "$(docker exec "$container" stat -c '%U:%G' /home/daniel/.host_check)" = 'daniel:daniel'

echo '[6/8] SNMP exposes the real process table and the intended TTP host identity'
docker exec "$container" snmpget -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.1.5.0 | grep -Fq 'pandora.panda.ttp'
docker exec "$container" snmpget -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.1.4.0 | grep -Fq 'daniel@panda.ttp'
for attempt in $(seq 1 40); do
  if docker exec "$container" pgrep -x host_check >/dev/null; then break; fi
  sleep 1
done
docker exec "$container" pgrep -x host_check >/dev/null
if ! docker exec "$container" snmpwalk -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.2 | grep -Fq host_check; then
  echo 'host_check is missing from the SNMP process MIB' >&2
  docker exec "$container" tail -n 80 /var/log/pandora/host_check.log >&2 || true
  docker exec "$container" pgrep -a -f '[h]ost_check' | sed -E 's/(-p )[A-Za-z0-9_.-]+/\\1REDACTED/g' >&2 || true
  exit 1
fi
daniel_password="$(docker exec "$container" cat /etc/pandora/daniel-password)"
docker exec "$container" snmpwalk -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -Fq -- "-u daniel -p $daniel_password"
docker exec "$container" snmpwalk -v2c -c public -On 127.0.0.1 .1.3.6.1.2.1.25.4.2.1.5 | grep -Fq -- "sleep 30; /bin/bash -c '/usr/bin/host_check -u daniel -p $daniel_password'"

echo '[7/9] Pandora server and Apache mpm-itk use the no-extra-capability mode'
docker exec "$container" pgrep -f '[p]andora_server' >/dev/null
docker exec "$container" apache2ctl -M 2>/dev/null | grep -F mpm_itk
docker exec "$container" grep -Fx 'EnableCapabilities off' /etc/apache2/conf-available/pandora-itk.conf
docker exec "$container" grep -Fx 'LimitUIDRange 1 2147483647' /etc/apache2/conf-available/pandora-itk.conf
docker exec "$container" grep -Fx 'LimitGIDRange 0 2147483647' /etc/apache2/conf-available/pandora-itk.conf
echo 'Apache/entrypoint capability diagnostics:'
docker exec "$container" sh -lc 'for pid in 1 $(pgrep -o -x apache2 2>/dev/null || true); do [ -r "/proc/$pid/status" ] || continue; echo "PID=$pid"; grep -E "^(Uid|Gid|CapInh|CapPrm|CapEff|CapBnd|NoNewPrivs|Seccomp):" "/proc/$pid/status"; done'

echo '[8/9] mpm-itk web execution cannot use the SUID backup helper'
docker exec "$container" rm -f /root/.backup/pandora-backup.tar.gz
docker exec -i "$container" sh -c 'cat > /var/www/pandora/pandora_console/ci-mpm-itk.php' <<'PHP'
<?php
header('Content-Type: text/plain');
echo 'request uid=' . trim(shell_exec('id -u')) . "\n";
echo 'request gid=' . trim(shell_exec('id -g')) . "\n";
$status = file_get_contents('/proc/self/status');
if (preg_match('/^NoNewPrivs:\\s+(\\d+)/m', $status, $match)) echo 'web NoNewPrivs=' . $match[1] . "\n";
if (preg_match('/^Seccomp:\\s+(\\d+)/m', $status, $match)) echo 'web Seccomp=' . $match[1] . "\n";
if (preg_match('/^Seccomp_filters:\\s+(\\d+)/m', $status, $match)) echo 'web SeccompFilters=' . $match[1] . "\n";
$output = [];
$exit = 0;
exec('/usr/bin/pandora_backup 2>&1', $output, $exit);
echo implode("\n", $output) . "\nexit=" . $exit . "\n";
PHP
docker exec "$container" curl -fsS -H 'Host: pandora.panda.ttp' http://127.0.0.1/pandora_console/ci-mpm-itk.php > "$tmp/web-output"
grep -F 'request uid=1000' "$tmp/web-output"
grep -F 'request gid=1000' "$tmp/web-output"
grep -F 'web Seccomp=2' "$tmp/web-output"
grep -F 'web NoNewPrivs=1' "$tmp/web-output"
test "$(awk -F= '/^web SeccompFilters=/{print $2}' "$tmp/web-output")" -ge 2
grep -F 'Backup failed!' "$tmp/web-output"
! docker exec "$container" test -e /root/.backup/pandora-backup.tar.gz
docker exec "$container" rm -f /var/www/pandora/pandora_console/ci-mpm-itk.php

echo '[9/9] the SUID helper succeeds from a normal Matt SSH session'
ssh-keygen -q -t ed25519 -N '' -f "$tmp/pandora-ci-key"
docker cp "$tmp/pandora-ci-key.pub" "$container:/tmp/pandora-ci-key.pub"
docker exec "$container" sh -lc 'cat /tmp/pandora-ci-key.pub >> /home/matt/.ssh/authorized_keys && chown matt:matt /home/matt/.ssh/authorized_keys && chmod 0600 /home/matt/.ssh/authorized_keys'
ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -i "$tmp/pandora-ci-key" -p 12222 matt@127.0.0.1 'grep -E "^(NoNewPrivs|Seccomp):" /proc/self/status; /usr/bin/pandora_backup' > "$tmp/ssh-output"
cat "$tmp/ssh-output"
grep -F 'Backup successful!' "$tmp/ssh-output"
awk '$1 == "NoNewPrivs:" && $2 == "0" { found = 1 } END { exit !found }' "$tmp/ssh-output"
owner="$(docker exec "$container" stat -c '%U:%G' /root/.backup/pandora-backup.tar.gz)"
echo "backup archive owner=$owner"
test "$owner" = 'root:matt'

echo 'Daniel password from the SNMP process entry also authenticates over SSH'
SSHPASS="$daniel_password" sshpass -e ssh \
  -o BatchMode=no -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
  -p 12222 daniel@127.0.0.1 \
  'test "$(id -un)" = daniel && test -s "$HOME/.host_check" && grep -F pandora-core "$HOME/.host_check"' \
  > "$tmp/daniel-ssh"
test -s "$tmp/daniel-ssh"
