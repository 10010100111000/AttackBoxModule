#!/bin/sh
set -eu

mkdir -p /run/rpcbind
rpcbind -w -r
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  if rpcinfo -p 127.0.0.1 >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
rpcinfo -p 127.0.0.1 >/dev/null
unfsd -n 2049 -m 2049 -e /etc/exports
exec /usr/local/bin/footprinting-entrypoint
