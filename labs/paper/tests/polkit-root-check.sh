#!/usr/bin/env bash
set -euo pipefail

: "${PASSWORD:?Administrator SSH password is required}"
: "${ADMIN_PASSWORD:?Administrator sudo password is required}"
: "${TARGET_IP:?TARGET_IP is required}"
ADMIN_USER="${ADMIN_USER:-paperadmin}"

ROOT_FLAG=$(jq -r '.flags.root' labs/paper/flags/releases/0.1.0.json)
SSH_OPTIONS=(-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=8)

REMOTE_USER=$(sshpass -p "$PASSWORD" ssh "${SSH_OPTIONS[@]}" \
  "$ADMIN_USER@$TARGET_IP" 'id -un')
test "$REMOTE_USER" = "$ADMIN_USER"

REMOTE_GROUPS=$(sshpass -p "$PASSWORD" ssh "${SSH_OPTIONS[@]}" \
  "$ADMIN_USER@$TARGET_IP" 'id -nG')
printf '%s\n' "$REMOTE_GROUPS" | tr ' ' '\n' | grep -qx wheel

REMOTE_UID=$(printf '%s\n' "$ADMIN_PASSWORD" | sshpass -p "$PASSWORD" ssh \
  "${SSH_OPTIONS[@]}" "$ADMIN_USER@$TARGET_IP" "sudo -S -p '' id -u" 2>/dev/null | tail -n 1)
test "$REMOTE_UID" = '0'

EXPECTED_HASH=$(printf '%s\n' "$ROOT_FLAG" | sha256sum | awk '{print $1}')
REMOTE_HASH=$(printf '%s\n' "$ADMIN_PASSWORD" | sshpass -p "$PASSWORD" ssh \
  "${SSH_OPTIONS[@]}" "$ADMIN_USER@$TARGET_IP" \
  "sudo -S -p '' sha256sum /root/root.txt" 2>/dev/null | awk '{print $1}')
test "$REMOTE_HASH" = "$EXPECTED_HASH"

echo '[e2e] exploit-created administrator authenticates, reaches sudo UID 0 and reads the exact Root Flag'
