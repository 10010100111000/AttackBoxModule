#!/bin/sh
set -eu
curl -fsS --max-time 3 -H 'Host: forge.test' http://127.0.0.1/health | grep -qx ok
curl -fsS --max-time 3 -H 'Host: forge.test' http://127.0.0.1/ | grep -qi 'Forge Gallery'
curl -fsS --max-time 3 -H 'Host: admin.forge.test' http://127.0.0.1/announcements | grep -qi 'An internal ftp server'
ss -lnt | grep -q ':22 '
ss -lnt | grep -q '127.0.0.1:21'
