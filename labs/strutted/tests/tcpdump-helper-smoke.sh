#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
helper="$(mktemp /tmp/strutted-tcpdump-helper.XXXXXX)"
capture_log="$(mktemp /tmp/strutted-tcpdump-log.XXXXXX)"
marker="/home/james/.ttp-tcpdump-helper-uid"
capture_pid=""

cleanup() {
  if [ -n "$capture_pid" ]; then
    kill "$capture_pid" 2>/dev/null || true
    wait "$capture_pid" 2>/dev/null || true
  fi
  rm -f "$helper" "$marker" /home/james/.strutted-helper-*.pcap
}
trap cleanup EXIT

cat > "$helper" <<'SH'
#!/bin/sh
id -u > /home/james/.ttp-tcpdump-helper-uid
test -r /root/root.txt && echo readable >> /home/james/.ttp-tcpdump-helper-uid
chmod 0644 /home/james/.ttp-tcpdump-helper-uid
SH
chmod 0755 "$helper"

sudo -n /usr/sbin/tcpdump -ln -i lo -w /home/james/.strutted-helper-%S.pcap -G 1 -W 2 -z "$helper" -Z root >"$capture_log" 2>&1 &
capture_pid=$!
sleep 0.2
curl -fsS --max-time 5 http://127.0.0.1/ >/dev/null
wait "$capture_pid"
capture_pid=""

if [ ! -f "$marker" ]; then
  echo "tcpdump did not invoke the post-rotation helper; capture output:" >&2
  cat "$capture_log" >&2
  exit 1
fi
test "$(sed -n "1p" "$marker")" = "0"
test "$(sed -n "2p" "$marker")" = "readable"
echo "Strutted tcpdump post-rotation helper executed as root: PASS"
