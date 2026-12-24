#!/usr/bin/env bash
set -Eeuo pipefail
umask 027
if command -v chattr >/dev/null 2>&1 && chattr +i /opt/gnuplot/getdata.sh 2>/dev/null; then chmod 0733 /opt/gnuplot; else chmod 1733 /opt/gnuplot; fi
test -s /home/vdaisley/user.txt
test -s /root/root.txt
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -t
(umask 022; cron)
/usr/sbin/sshd -D -e &
sshd_pid=$!
apachectl -D FOREGROUND &
apache_pid=$!
cleanup() {
  trap - EXIT INT TERM
  kill -TERM "$apache_pid" "$sshd_pid" 2>/dev/null || true
  wait "$apache_pid" "$sshd_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
wait -n "$apache_pid" "$sshd_pid"
status=$?
exit "$status"
