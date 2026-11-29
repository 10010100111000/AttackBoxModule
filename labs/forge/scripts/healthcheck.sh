#!/bin/sh
set -eux
echo "LISTENERS"
ss -lnt || true
echo "CHECK Flask health"
curl -fsS --max-time 3 http://127.0.0.1:5000/health | grep -qx ok
echo "CHECK public Apache vhost"
curl -fsS --max-time 3 -H 'Host: forge.test' http://127.0.0.1/ | grep -qi 'Forge Gallery'
echo "CHECK internal Apache vhost"
curl -fsS --max-time 3 -H 'Host: admin.forge.test' http://127.0.0.1/announcements | grep -qi 'An internal ftp server'
echo "CHECK SSH listener"
ss -lnt | grep -q ':22 '
echo "CHECK loopback FTP listener"
ss -lnt | grep -q '127.0.0.1:21'
