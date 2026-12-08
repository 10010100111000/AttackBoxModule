#!/bin/bash
set -euo pipefail

getent hosts gym.trytopwn.test | grep -q '127.0.0.1'
getent hosts ftp.trytopwn.test | grep -q '127.0.0.1'
getent hosts development-test.trytopwn.test | grep -q '127.0.0.1'
curl -fsS http://gym.trytopwn.test/ | grep -q 'IRONPULSE'
curl -fsSL http://ftp.trytopwn.test/accounts/ | grep -q 'IronPulse File Hosting'
portal_headers=$(mktemp)
portal_page=$(curl -fsS -D "$portal_headers" -H 'Origin: http://gym.trytopwn.test' http://ftp.trytopwn.test/accounts/create)
printf '%s' "$portal_page" | grep -q 'name="_token"'
grep -qi '^Access-Control-Allow-Origin: http://gym.trytopwn.test' "$portal_headers"
grep -qi '^Access-Control-Allow-Credentials: true' "$portal_headers"
rm -f "$portal_headers"
mariadb-admin ping --silent
test -s /run/crossfit/reviewbot.ready
ss -lnt | grep -q ':21 '
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
