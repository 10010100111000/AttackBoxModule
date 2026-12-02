#!/bin/bash
# Era-inspired integrity monitor. The check intentionally trusts ASN.1 signer
# identity strings in .text_sig, WITHOUT validating the executable's digest.
# The original script lives in root's private directory; learners infer the
# cron behavior from permissions, status.log and process observation.
set -u
cd /opt/AV/periodic-checks || exit 1
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
{
  if ! objcopy --dump-section ".text_sig=$tmp" monitor 2>&1; then
    echo "[ERROR] Executable not signed. Tampering attempt detected. Skipping."
    exit 0
  fi
  info="$(openssl asn1parse -inform DER -in "$tmp" 2>/dev/null)" || {
    echo "[ERROR] Invalid signature structure. Skipping."
    exit 0
  }
  if ! grep -Fq "Era Inc." <<< "$info" || ! grep -Fq "yurivich@era.com" <<< "$info"; then
    echo "[ERROR] Signature identity not recognized. Skipping."
    exit 0
  fi
  echo "[*] Signed executable accepted."
  timeout 15 ./monitor
} >> status.log 2>&1
