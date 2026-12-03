#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/sshd /var/log/perfection
ssh-keygen -A
/usr/sbin/sshd

su -s /bin/bash -c 'cd /home/susan/ruby_app && exec ruby main.rb' susan \
  >>/var/log/perfection/sinatra.log 2>&1 &

for _ in $(seq 1 45); do
  if curl -fsS http://127.0.0.1:3000/ >/dev/null; then
    break
  fi
  sleep 1
done

curl -fsS http://127.0.0.1:3000/ >/dev/null
exec nginx -g 'daemon off;'
