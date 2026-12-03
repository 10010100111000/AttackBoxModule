#!/bin/sh
set -eu

mysqladmin --protocol=socket -uroot ping --silent >/dev/null
curl -fsS -H 'Host: delivery.trytopwn.test' http://127.0.0.1/ | grep -q 'DELIVERY'
curl -fsS -H 'Host: helpdesk.delivery.trytopwn.test' http://127.0.0.1/ | grep -qi 'osticket'
curl -fsS http://127.0.0.1:8065/api/v4/system/ping | grep -q 'OK'
test -s /var/www/osticket/include/ost-config.php
grep -q "OSTINSTALLED" /var/www/osticket/include/ost-config.php
test -s /home/maildeliverer/user.txt
test -s /root/root.txt
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
ss -lnt | grep -q ':8065 '
test -s /run/delivery-seeded
