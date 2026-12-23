#!/bin/sh
set -eu

mkdir -p /var/lib/footprinting/ipmi-state
/usr/bin/ipmi_sim \
  -c /etc/footprinting/ipmi/lan.conf \
  -f /etc/footprinting/ipmi/system.emu \
  -s /var/lib/footprinting/ipmi-state \
  -n &
sim_pid=$!

cleanup() {
  kill "$sim_pid" 2>/dev/null || true
  wait "$sim_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

ready=0
for attempt in $(seq 1 20); do
  if /usr/bin/ipmitool -N 1 -R 0 -I lanplus -C 3 -H 127.0.0.1 -U admin -P trinity mc info >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
if [ "$ready" -ne 1 ]; then
  echo "OpenIPMI simulator did not become ready for IPMI 2.0 sessions." >&2
  exit 1
fi

/usr/bin/ipmitool -N 2 -R 0 -I lanplus -C 3 -H 127.0.0.1 -U admin -P trinity lan set 1 cipher_privs XaXaXXXXXXXXXXX
lan_info="$(/usr/bin/ipmitool -N 2 -R 0 -I lanplus -C 3 -H 127.0.0.1 -U admin -P trinity lan print 1)"
printf '%s\n' "$lan_info" | grep -Fq 'XaXaXXXXXXXXXXX'
if /usr/bin/ipmitool -N 1 -R 0 -I lanplus -C 0 -H 127.0.0.1 -U admin -P trinity mc info >/dev/null 2>&1; then
  echo "IPMI cipher suite 0 remained enabled; refusing to start." >&2
  exit 1
fi

echo "OpenIPMI BMC ready on UDP/623; cipher suites 1 and 3 are enabled."
wait "$sim_pid"
