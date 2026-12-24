#!/bin/bash
set -euo pipefail

mkdir -p /run/ipmi /var/lib/footprinting/ipmi-state
/usr/local/bin/footprinting-build-ipmi-fru /etc/footprinting/flags/1.9.0.json /run/ipmi/fru.bin
chmod 0644 /run/ipmi/fru.bin

/usr/local/bin/footprinting-start-ipmi &
ipmi_pid=$!
/usr/local/bin/start-nfs-and-footprinting &
main_pid=$!

cleanup() {
  kill "$main_pid" "$ipmi_pid" 2>/dev/null || true
  wait "$main_pid" 2>/dev/null || true
  wait "$ipmi_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

set +e
wait -n "$ipmi_pid" "$main_pid"
status=$?
set -e
echo "A footprinting service group exited unexpectedly (status=$status)." >&2
exit 1
