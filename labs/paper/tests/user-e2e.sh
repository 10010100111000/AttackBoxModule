#!/usr/bin/env bash
set -Eeuo pipefail

: "\${TARGET_IP:?TARGET_IP is required}"
: "\${RUNNER_TEMP:?RUNNER_TEMP is required}"

USER_FLAG=$(jq -r '.flags.user' labs/paper/flags/releases/0.1.0.json)
DWIGHT_PASSWORD=$(cat "$RUNNER_TEMP/paper-dwight-password")
test -n "$DWIGHT_PASSWORD"

sshpass -p "$DWIGHT_PASSWORD" ssh -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/dev/null -o PreferredAuthentications=password \
  -o PubkeyAuthentication=no -o ConnectTimeout=8 \
  "dwight@$TARGET_IP" 'id -un && cat /home/dwight/user.txt' \
  > "$RUNNER_TEMP/paper-user-flag.txt"

grep -qx 'dwight' "$RUNNER_TEMP/paper-user-flag.txt"
grep -Fq "$USER_FLAG" "$RUNNER_TEMP/paper-user-flag.txt"
echo '[e2e] SSH User Flag passed using the credential discovered by the bot check'
