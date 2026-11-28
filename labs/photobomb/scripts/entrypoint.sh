#!/bin/bash
set -euo pipefail
# CI generates versioned Flags, bakes them into the image and synchronizes
# the same answers with all Challenges that reuse this Lab.
if [ ! -s /home/wizard/user.txt ] || [ ! -s /root/root.txt ]; then
  echo "Photobomb: image-baked User and Root Flags are required" >&2
  exit 1
fi
chown wizard:wizard /home/wizard/user.txt
chmod 0644 /home/wizard/user.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt
mkdir -p /run/nginx /run/sshd
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
sshd_pid=$!
cd /home/wizard/photobomb
su-exec wizard ruby server.rb &
ruby_pid=$!
nginx -g 'daemon off;' &
nginx_pid=$!
wait -n "$sshd_pid" "$ruby_pid" "$nginx_pid"
status=$?
kill "$sshd_pid" "$ruby_pid" "$nginx_pid" 2>/dev/null || true
wait 2>/dev/null || true
exit "$status"
