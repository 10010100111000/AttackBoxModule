#!/usr/bin/env bash
set -euo pipefail

test -f /var/lib/linkvortex/seed-complete
mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null
apache2ctl -t >/dev/null
sshd -t
pgrep -x mysqld >/dev/null
pgrep -x apache2 >/dev/null
pgrep -x sshd >/dev/null
pgrep -f '/var/lib/ghost/current/index.js' >/dev/null
curl -fsS --max-time 5 -H 'Host: linkvortex.ttp' http://127.0.0.1/ | grep -Fq 'BitByBit Hardware'
curl -fsS --max-time 5 -H 'Host: dev.linkvortex.ttp' http://127.0.0.1/ | grep -Fq 'Launching Soon'
