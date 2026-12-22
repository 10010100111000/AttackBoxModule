#!/bin/bash
set -e
CERT=/home/bill/Certs/broscience.crt
[ -s "$CERT" ] || exit 0
SUBJECT="$(openssl x509 -in "$CERT" -noout -subject 2>/dev/null || true)"
CN="$(printf '%s' "$SUBJECT" | sed -n 's/.*CN[[:space:]]*=[[:space:]]*//p' | cut -d, -f1)"
# Deliberately unsafe: the original training boundary is shell evaluation of
# certificate Subject data in a root-run renewal script.
eval "printf '%s\\n' \"$CN\" >/dev/null"
