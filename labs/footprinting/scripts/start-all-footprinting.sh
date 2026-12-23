#!/bin/sh
set -eu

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

while :; do
  if ! kill -0 "$ipmi_pid" 2>/dev/null; then
    echo "IPMI simulator stopped unexpectedly." >&2
    exit 1
  fi
  if ! kill -0 "$main_pid" 2>/dev/null; then
    if wait "$main_pid"; then
      exit 0
    else
      exit $?
    fi
  fi
  sleep 1
done
