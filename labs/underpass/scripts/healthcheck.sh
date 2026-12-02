#!/bin/sh
set -eu
curl -fsS -o /dev/null http://127.0.0.1/daloradius/app/operators/login.php
nc -z 127.0.0.1 22
mariadb-admin ping --silent >/dev/null
snmpget -v2c -c public -On -t 2 -r 0 127.0.0.1 .1.3.6.1.2.1.1.5.0 | grep -q UnDerPass
