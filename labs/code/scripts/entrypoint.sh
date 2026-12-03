#!/bin/bash
set -euo pipefail
mkdir -p /run/sshd
printf '%s\n' 'martin:nafeelswordsmaster' | chpasswd
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
ssh_pid=$!
trap 'kill "$ssh_pid" "$web_pid" 2>/dev/null || true' EXIT
cd /home/app-production/app
runuser -u app-production -- gunicorn --workers 1 --timeout 30 --bind 0.0.0.0:5000 app:app &
web_pid=$!
wait -n "$ssh_pid" "$web_pid"
