#!/bin/sh
set -eu
status="$(supervisorctl -c /etc/supervisor/conf.d/footprinting.conf status)"
if ! pgrep -x ipmi_sim >/dev/null; then
  echo "IPMI simulator process is not running." >&2
  exit 1
fi
printf '%s\n' "$status" | grep -c ' RUNNING ' | grep -qx '11'
python3 - <<'PY'
from pathlib import Path

listeners = []
for table in ('/proc/net/tcp', '/proc/net/tcp6'):
    for line in Path(table).read_text().splitlines()[1:]:
        fields = line.split()
        local_address = fields[1]
        if fields[3] == '0A' and local_address.rsplit(':', 1)[-1].upper() == '0CEA':
            listeners.append((table, local_address))
expected = [('/proc/net/tcp', '0100007F:0CEA')]
if listeners != expected:
    raise SystemExit(f'MariaDB must listen only on 127.0.0.1:3306; found {listeners!r}')
PY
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
