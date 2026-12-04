#!/usr/bin/env bash
set -Eeuo pipefail
curl -fsS --max-time 5 http://127.0.0.1/ | grep -q 'Strutted'
curl -fsS --max-time 5 http://127.0.0.1/how | grep -q 'How it works'
curl -fsS --max-time 5 http://127.0.0.1/about | grep -q 'About Strutted'
curl -fsS --max-time 5 http://127.0.0.1/download.action -o /tmp/strutted-health.zip
test "$(head -c 2 /tmp/strutted-health.zip)" = "PK"
rm -f /tmp/strutted-health.zip
pgrep -x sshd >/dev/null
pgrep -f 'org.apache.catalina.startup.Bootstrap' >/dev/null
test -x /usr/sbin/tcpdump
