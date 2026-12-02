#!/bin/bash
set -euo pipefail
test -s /var/www/html/user_aeT1xa.txt
test -s /home/www-data/web.txt
test -s /home/aleks/user.txt
test -s /root/root.txt
test -s /home/aleks/.local/share/pswm/pswm
mkdir -p /run/sshd /run/apache2 /var/lock/apache2
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
ssh_pid=$!
/usr/sbin/apache2ctl -D FOREGROUND &
apache_pid=$!
stop() {
  kill "$apache_pid" "$ssh_pid" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap stop EXIT INT TERM
wait -n "$apache_pid" "$ssh_pid"
