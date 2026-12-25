#!/bin/bash
set -euo pipefail
echo "healthcheck: web"
curl -fsS --max-time 3 http://127.0.0.1/ | grep -q 'Admin Login'
echo "healthcheck: database"
test -s /var/www/html/private_34eee5d2/db.sqlite
echo "healthcheck: tmux"
runuser -u sadm -- env HOME=/home/sadm tmux has-session -t sadm_session
for port in 22 80 512 513 514; do
 echo "healthcheck: port $port"
 nc -z -w 2 127.0.0.1 "$port"
done
