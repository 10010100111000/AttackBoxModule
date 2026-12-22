#!/usr/bin/env bash
set -euo pipefail

test -f /var/www/chamilo/app/config/configuration.php
test -f /var/www/.private/service.flag
test -f /home/mtz/user.txt
test -f /root/root.txt

mysqladmin -uroot --protocol=socket --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null

ss -lnt | grep -q ':22 '
pgrep -x sshd >/dev/null
pgrep -x cron >/dev/null
pgrep -x apache2 >/dev/null

status="$(curl -sS --noproxy '*' --max-time 4 -o /dev/null -w '%{http_code}' http://127.0.0.1/)"
test "${status}" = "302"

curl -fsS --noproxy '*' --max-time 4 -H 'Host: permx.trytopwn.test' http://127.0.0.1/ | grep -q 'PermX'
curl -fsS --noproxy '*' --max-time 4 -H 'Host: lms.permx.trytopwn.test' http://127.0.0.1/ | grep -q 'PermX Online Campus'
