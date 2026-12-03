#!/bin/bash
set -euo pipefail
curl --fail --silent --show-error --resolve cat.trytopwn.test:80:127.0.0.1 \
    http://cat.trytopwn.test/ >/dev/null
curl --fail --silent --show-error http://127.0.0.1:3000/api/v1/version >/dev/null
ss -ltn | grep -q ':22 '
ss -ltn | grep -q '127.0.0.1:25'
ss -ltn | grep -q '127.0.0.1:3000'
pgrep -f '/opt/cat/scripts/reviewer.py' >/dev/null
test -s /databases/cat.db
test -s /home/axel/user.txt
test -s /root/root.txt
grep -q 'loginPassword=' /var/log/apache2/access.log
