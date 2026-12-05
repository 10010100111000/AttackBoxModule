#!/bin/sh
set -eu

# Health is readiness-only. Full content and forwarding assertions live in
# the independent acceptance script, avoiding curl/grep short-pipe races here.
curl -fsS --max-time 4 -o /dev/null http://127.0.0.1:55555/
curl -fsS --max-time 4 -o /dev/null http://127.0.0.1:55555/web
curl -fsS --max-time 4 -o /dev/null http://127.0.0.1:80/
curl -fsS --max-time 4 -o /dev/null http://127.0.0.1:80/js/main.js
pgrep -u rbaskets -f '[r]equest-baskets' >/dev/null
pgrep -u puma -f '[s]erver.py' >/dev/null
pgrep -x sshd >/dev/null
ss -lnt | grep -q '127.0.0.1:80 '
test -s /home/puma/.maltrail/trails.csv
test -s /home/puma/user.txt
test "$(stat -c '%U:%a' /home/puma/user.txt)" = "puma:400"
