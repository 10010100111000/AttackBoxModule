#!/bin/sh
set -eu
ROOT="$(CDPATH= cd -- "$(dirname "$0")/../../.." && pwd)"
PYTHON="${PYTHON:-python3}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
: > "$TMP/cookies"
mkdir -p "$TMP/font-fixtures"
FONT_FIXTURE_DIR="$TMP/font-fixtures" "$PYTHON" "$ROOT/labs/variatype/tests/generate_font_fixtures.py"
curl -sSL -b "$TMP/cookies" -c "$TMP/cookies" -H 'Host: variatype.test' \
  -F "designspace=@$TMP/font-fixtures/config.designspace;type=application/xml" \
  -F "masters=@$TMP/font-fixtures/master-light.ttf;type=font/ttf" \
  -F "masters=@$TMP/font-fixtures/master-bold.ttf;type=font/ttf" \
  http://127.0.0.1:18080/tools/variable-font-generator/process \
  -o "$TMP/result.html"
if ! grep -q 'Download font' "$TMP/result.html"; then cat "$TMP/result.html"; docker logs variatype-ci; exit 1; fi
URL="$(grep -oE 'href="/download/[A-Za-z0-9_-]+"' "$TMP/result.html" | head -n1 | cut -d '"' -f2)"
test -n "$URL"
curl -fsS -H 'Host: variatype.test' "http://127.0.0.1:18080$URL" -o "$TMP/generated.ttf"
test "$(wc -c < "$TMP/generated.ttf")" -gt 500
echo "normal variable-font generation and download: PASS"
