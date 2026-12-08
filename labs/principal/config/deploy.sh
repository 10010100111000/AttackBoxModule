#!/bin/bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: deploy.sh <public-key-file> <principal>" >&2
  exit 2
fi

public_key="$1"
principal="$2"
if [[ ! -f "$public_key" ]]; then
  echo "Public key file not found" >&2
  exit 1
fi

exec ssh-keygen -s /opt/principal/ssh/ca \
  -I "deployment-$(basename "$public_key")" \
  -n "$principal" -V +15m "$public_key"
