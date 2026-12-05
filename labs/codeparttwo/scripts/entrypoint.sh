#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/sshd
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -t
/usr/sbin/sshd -D -e &
sshd_pid=$!

cd /home/app/app
runuser -u app -- /usr/local/bin/gunicorn \
  --workers 1 \
  --timeout 30 \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  app:app &
web_pid=$!

cleanup() {
  kill "$sshd_pid" "$web_pid" 2>/dev/null || true
  wait "$sshd_pid" "$web_pid" 2>/dev/null || true
}
trap cleanup EXIT TERM INT

wait -n "$sshd_pid" "$web_pid"
