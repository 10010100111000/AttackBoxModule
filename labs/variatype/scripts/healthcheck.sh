#!/bin/sh
set -eu
curl -fsS -H 'Host: variatype.test' http://127.0.0.1/ >/dev/null
curl -fsS -H 'Host: variatype.test' http://127.0.0.1/services >/dev/null
curl -fsS -H 'Host: variatype.test' http://127.0.0.1/tools/variable-font-generator >/dev/null
curl -fsS -H 'Host: portal.variatype.test' http://127.0.0.1/ >/dev/null
test -s /var/www/portal.variatype.test/public/.git/HEAD
test -f /home/steve/user.txt
test -f /root/root.txt
pgrep -x nginx >/dev/null
pgrep -x cron >/dev/null
pgrep -f '[p]hp-fpm: master process' >/dev/null
pgrep -x sshd >/dev/null
