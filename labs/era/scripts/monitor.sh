#!/bin/bash
# Recreates the original trust mistake: parses a signed ELF section but never
# cryptographically verifies it against an approved digest or certificate.
set -u
cd /opt/AV/periodic-checks || exit 1
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
{
  if ! objcopy --dump-section ".text_sig=$tmp" monitor 2>&1; then
    echo "[ERROR] Executable not signed. Skipping."
    exit 0
  fi
  if ! openssl cms -inform DER -cmsout -print -in "$tmp" 2>/dev/null | grep -Fq 'Era Inc.'; then
    echo "[ERROR] Signature identity not recognized. Skipping."
    exit 0
  fi
  echo "[*] Signed executable accepted."
  timeout 15 ./monitor
} >> status.log 2>&1
