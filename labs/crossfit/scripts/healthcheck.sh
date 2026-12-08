#!/bin/bash
set -euo pipefail

curl -fsS -H 'Host: gym.trytopwn.test' http://127.0.0.1/ | grep -q 'IRONPULSE'
curl -fsSL -H 'Host: ftp.trytopwn.test' http://127.0.0.1/accounts/ | grep -q 'IronPulse File Hosting'
mariadb-admin ping --silent
test -s /run/crossfit/reviewbot.ready
ss -lnt | grep -q ':21 '
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
