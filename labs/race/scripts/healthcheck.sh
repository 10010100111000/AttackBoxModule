#!/bin/sh
set -eu
curl -fsS http://127.0.0.1/ | grep -q '/racers/'
curl -fsS http://127.0.0.1/racers/ >/dev/null
status=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1/phpsysinfo/)
test "$status" = 401
curl -fsS -u admin:admin http://127.0.0.1/phpsysinfo/ | grep -qi 'phpSysInfo'
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub >/dev/null
id max >/dev/null
test -x /usr/local/bin/secure-cron-runner.sh
