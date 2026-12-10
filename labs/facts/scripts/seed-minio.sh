#!/bin/bash
set -euo pipefail

MINIO_ROOT_USER_VALUE="facts-root"
MINIO_ROOT_PASSWORD_VALUE="facts-root-password-change-for-lab"
FACTS_S3_ACCESS_KEY="facts-cms"
FACTS_S3_SECRET_KEY="$(cat /opt/facts-seed/cms_admin.txt)"

export MC_CONFIG_DIR=/root/.mc
mc alias set local http://127.0.0.1:54321 "$MINIO_ROOT_USER_VALUE" "$MINIO_ROOT_PASSWORD_VALUE" --api S3v4 >/dev/null

ready=0
for attempt in $(seq 1 90); do
  if mc admin info local >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
test "$ready" = "1"

mc mb --ignore-existing local/internal
mc mb --ignore-existing local/randomfacts
mc anonymous set download local/randomfacts
mc cp /opt/facts-seed/logo.svg local/randomfacts/logo.svg
mc cp /opt/facts-seed/research-notes.svg local/randomfacts/research-notes.svg
mc cp /opt/facts-seed/claim-verification.svg local/randomfacts/claim-verification.svg
mc cp /opt/facts-seed/id_ed25519 local/internal/id_ed25519

mc admin policy create local facts-cms /etc/minio/facts-cms-policy.json >/dev/null 2>&1 || true
mc admin user add local "$FACTS_S3_ACCESS_KEY" "$FACTS_S3_SECRET_KEY" >/dev/null 2>&1 || true
mc admin policy attach local facts-cms --user "$FACTS_S3_ACCESS_KEY"
