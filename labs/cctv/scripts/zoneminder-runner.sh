#!/usr/bin/env bash
set -euo pipefail

for _ in $(seq 1 180); do
  if [ -f /var/lib/cctv/db-initialized ]; then
    exec /usr/bin/zmpkg.pl start
  fi
  sleep 1
done

echo "CCTV: ZoneMinder did not start because database initialization did not finish" >&2
exit 1
