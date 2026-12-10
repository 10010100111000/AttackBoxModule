#!/usr/bin/env bash
set -Eeuo pipefail

: "${TARGET_IP:?TARGET_IP is required}"
: "${RECOVERED_CREDENTIAL_FILE:?RECOVERED_CREDENTIAL_FILE is required}"

export TARGET_IP RECOVERED_CREDENTIAL_FILE
bash labs/paper/tests/web-smoke.sh
bash labs/paper/tests/user-e2e.sh
