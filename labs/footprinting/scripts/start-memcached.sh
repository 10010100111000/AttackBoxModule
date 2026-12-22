#!/bin/bash
set -euo pipefail
memcached -u memcache -m 16 -p 11211 -l 0.0.0.0 &
pid=$!
for _ in $(seq 1 40); do
  if (exec 3<>/dev/tcp/127.0.0.1/11211) 2>/dev/null; then break; fi
  sleep 0.25
done
value="$(cat /etc/footprinting/memcached.flag)"
private_value="$(cat /etc/footprinting/memcached-private.flag)"
exec 3<>/dev/tcp/127.0.0.1/11211
printf 'set audit_flag 0 0 %s\r\n%s\r\nset migration_note 0 0 %s\r\n%s\r\n' "${#value}" "$value" "${#private_value}" "$private_value" >&3
IFS= read -r _ <&3
IFS= read -r _ <&3
wait "$pid"
