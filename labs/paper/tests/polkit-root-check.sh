#!/usr/bin/env bash
set -euo pipefail
ROOT_FLAG=$(jq -r '.flags.root' labs/paper/flags/releases/0.1.0.json)
REMOTE_GROUPS=$(sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null "paperadmin@$TARGET_IP" 'id -nG')
printf '%s\n' "$REMOTE_GROUPS" | tr ' ' '\n' | grep -qx wheel
EXPECTED_HASH=$(printf '%s\n' "$ROOT_FLAG" | sha256sum | awk '{print $1}')
REMOTE_HASH=$(sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/dev/null "paperadmin@$TARGET_IP" \
  "printf '%s\\n' '$ADMIN_PASSWORD' | sudo -S -p '' sha256sum /root/root.txt" \
  | awk '{print $1}')
test "$REMOTE_HASH" = "$EXPECTED_HASH"
echo '[e2e] root flag file hash matches the versioned manifest'
