#!/bin/bash
set -euo pipefail
umask 022

check_flag() {
  local path="$1"
  local owner="$2"
  local mode="$3"
  test -s "$path"
  test "$(stat -c '%U:%G:%a' "$path")" = "$owner:$mode"
  grep -Eq '^TTP\{[a-z2-7]{16}\}$' "$path"
}

check_flag /home/joanna/user.txt joanna:joanna 600
check_flag /root/root.txt root:root 600
test "$(stat -c '%U:%G:%a' /home/joanna)" = "joanna:internalapp:710"
test "$(stat -c '%U:%G:%a' /home/joanna/.ssh)" = "joanna:internalapp:710"
test "$(stat -c '%U:%G:%a' /home/joanna/.ssh/id_rsa)" = "joanna:internalapp:640"
test "$(stat -c '%U:%G:%a' /home/joanna/.ssh/authorized_keys)" = "joanna:joanna:600"
test "$(stat -c '%U:%G:%a' /var/lib/openadmin-internal-sessions)" = "internalapp:internalapp:700"
test "$(stat -c '%U:%G:%a' /var/www/internal)" = "root:internalapp:751"

mkdir -p /run/sshd /var/run/mysqld
chown mysql:mysql /var/run/mysqld
ssh-keygen -A >/dev/null 2>&1
service mysql start
service php7.2-fpm start

cleanup() {
  kill "${sshd_pid:-}" "${apache_pid:-}" 2>/dev/null || true
  service php7.2-fpm stop >/dev/null 2>&1 || true
  service mysql stop >/dev/null 2>&1 || true
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

/usr/sbin/sshd -D -e &
sshd_pid=$!
apache2ctl -D FOREGROUND &
apache_pid=$!
wait -n "$sshd_pid" "$apache_pid"
