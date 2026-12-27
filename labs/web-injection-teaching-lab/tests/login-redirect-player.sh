#!/bin/sh
# Source-integrated login flow check. Formal player E2E requires G3.5 PASS.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"
COOKIE_JAR="$(mktemp)"
HEADERS="$(mktemp)"
trap 'rm -f "$COOKIE_JAR" "$HEADERS"' EXIT HUP INT TERM

normal="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
  --dump-header "$HEADERS" --cookie-jar "$COOKIE_JAR" \
  --data-urlencode 'email=taylor@example.test' \
  --data-urlencode 'password=northstar2026' \
  "$BASE_URL/account/login.php")"
test "$normal" = 302
grep -Fqi 'Location: /account/index.php' "$HEADERS"

external="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
  --dump-header "$HEADERS" \
  --data-urlencode 'email=taylor@example.test' \
  --data-urlencode 'password=northstar2026' \
  --data-urlencode 'next=https://training.example/portal-return' \
  "$BASE_URL/account/login.php")"
test "$external" = 302
grep -Fqi 'Location: https://training.example/portal-return' "$HEADERS"
echo 'Login redirect destination follows untrusted return-to input.'
