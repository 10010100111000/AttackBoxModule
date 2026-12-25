#!/bin/bash
set -euo pipefail
curl -fsS --max-time 3 http://127.0.0.1/ | grep -q 'Admin Login'
test -s /var/www/html/private_34eee5d2/db.sqlite
runuser -u sadm -- env HOME=/home/sadm tmux has-session -t sadm_session
for port in 22 80 512 513 514; do nc -z -w 2 127.0.0.1 "$port"; done
