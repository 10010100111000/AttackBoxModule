#!/bin/bash
set -euo pipefail

curl -fsS -H 'Host: gym.trytopwn.test' http://127.0.0.1/ | grep -q 'IRONPULSE'
curl -fsSL -H 'Host: ftp.trytopwn.test' http://127.0.0.1/accounts/ | grep -q 'IronPulse File Hosting'
portal_headers=$(mktemp)
portal_page=$(curl -fsS -D "$portal_headers" -H 'Host: ftp.trytopwn.test' -H 'Origin: http://gym.trytopwn.test' http://127.0.0.1/accounts/create)
printf '%s' "$portal_page" | grep -q 'name="_token"'
grep -qi '^Access-Control-Allow-Origin: http://gym.trytopwn.test' "$portal_headers"
grep -qi '^Access-Control-Allow-Credentials: true' "$portal_headers"
rm -f "$portal_headers"
mariadb-admin ping --silent
test -s /run/crossfit/reviewbot.ready
ss -lnt | grep -q ':21 '
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
