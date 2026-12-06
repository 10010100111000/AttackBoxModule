#!/bin/bash
set -euo pipefail

curl --max-time 3 -fsS -H 'Host: caption.ttp' http://127.0.0.1:80/healthz >/dev/null
curl --max-time 5 -fsS http://127.0.0.1:8080/ >/dev/null

test -s /home/margo/.ssh/id_ecdsa
test -s /home/margo/user.txt
test -s /root/root.txt
test -s /opt/caption/flags/web.txt
test -s /opt/caption/flags/proxy.txt

listeners="$(ss -lnt)"
for port in 22 80 8080; do
  printf '%s\n' "$listeners" | grep -Eq "0\.0\.0\.0:$port[[:space:]]|\*:$port[[:space:]]"
done

for port in 3923 6081 6082 8000 9090; do
  printf '%s\n' "$listeners" | grep -Eq "127\.0\.0\.1:$port[[:space:]]"
  if printf '%s\n' "$listeners" | grep -Eq "0\.0\.0\.0:$port[[:space:]]|\*:$port[[:space:]]"; then
    exit 1
  fi
done

supervisorctl -c /etc/supervisor/supervisord.conf status adminbrowser | grep -q 'RUNNING'
