#!/bin/bash
set -euo pipefail

getent hosts gym.ttp | grep -q '127.0.0.1'
getent hosts ftp.ttp | grep -q '127.0.0.1'
getent hosts dev.ironpulse.ttp | grep -q '127.0.0.1'
curl -fsS http://gym.ttp/ | grep -q 'IRONPULSE'
curl -fsSL http://ftp.ttp/accounts/ | grep -q 'IronPulse File Hosting'
portal_headers=$(mktemp)
portal_page=$(curl -fsS -D "$portal_headers" -H 'Origin: http://gym.ttp' http://ftp.ttp/accounts/create)
printf '%s' "$portal_page" | grep -q 'name="_token"'
grep -qi '^Access-Control-Allow-Origin: http://gym.ttp' "$portal_headers"
grep -qi '^Access-Control-Allow-Credentials: true' "$portal_headers"
rm -f "$portal_headers"
mariadb-admin ping --silent
test -s /run/crossfit/reviewbot.ready
ss -lnt | grep -q ':21 '
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
