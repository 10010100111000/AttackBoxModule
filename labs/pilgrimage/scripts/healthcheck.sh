#!/bin/bash
set -euo pipefail

curl --fail --silent --show-error -H 'Host: pilgrimage.ttp' http://127.0.0.1/ >/dev/null
curl --fail --silent --show-error http://127.0.0.1/.git/HEAD | grep -q 'refs/heads/master'
ss -ltn | grep -q ':22 '
ss -ltn | grep -q ':80 '
pgrep -f '/usr/sbin/malwarescan.sh' >/dev/null
pgrep -x inotifywait >/dev/null
test -s /var/db/pilgrimage
test -s /home/emily/user.txt
test -s /root/root.txt
