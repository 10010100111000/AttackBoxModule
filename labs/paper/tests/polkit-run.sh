#!/usr/bin/env bash
set -euo pipefail

: "${PASSWORD:?Dwight SSH password is required}"
: "${ADMIN_PASSWORD:?Administrator password is required}"
: "${TARGET_IP:?TARGET_IP is required}"

SSH_USER="${SSH_USER:-dwight}"
ADMIN_USER="${ADMIN_USER:-paperadmin}"
SSH_OPTIONS=(-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=8)
REMOTE_COMMAND="bash /tmp/paper-polkit-poc.sh -u='$ADMIN_USER' -p='$ADMIN_PASSWORD' -f=y"

sshpass -p "$PASSWORD" ssh "${SSH_OPTIONS[@]}" \
  "$SSH_USER@$TARGET_IP" "$REMOTE_COMMAND"
