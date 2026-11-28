#!/bin/bash
set -euo pipefail

# User and Root Flags are baked into this versioned image by CI.
# Runtime startup never generates, rotates or accepts Flag environment variables.
for flag_file in /home/arrexel/user.txt /root/root.txt; do
  if [[ ! -s "$flag_file" ]] || ! grep -Eq '^TTP\\{[a-z2-7]{16}\\}$' "$flag_file"; then
    echo "Bashed: missing or invalid baked Flag: $flag_file" >&2
    exit 1
  fi
done

chown arrexel:arrexel /home/arrexel/user.txt
chmod 0644 /home/arrexel/user.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt

mkdir -p /var/run/apache2
cron -f &
cron_pid=$!
apache2ctl -D FOREGROUND &
apache_pid=$!
wait -n "$cron_pid" "$apache_pid"
status=$?
kill "$cron_pid" "$apache_pid" 2>/dev/null || true
wait 2>/dev/null || true
exit "$status"
