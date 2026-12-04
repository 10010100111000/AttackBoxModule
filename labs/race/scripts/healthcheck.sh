#!/bin/sh
set -eu
curl -fsS http://127.0.0.1/ | grep -q '/racers/'
curl -fsS http://127.0.0.1/racers/ >/dev/null
curl -fsS http://127.0.0.1/racers/admin/login >/dev/null
status=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1/phpsysinfo/)
test "$status" = 401
curl -fsS -u admin:admin http://127.0.0.1/phpsysinfo/ | grep -qi 'phpSysInfo'
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub >/dev/null
bash -c 'echo > /dev/tcp/127.0.0.1/22'
pgrep -x cron >/dev/null
pgrep -x mailpit >/dev/null
bash -c 'echo > /dev/tcp/127.0.0.1/1025'
curl -fsS http://127.0.0.1:8025/ >/dev/null
