#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8080}"
WORKDIR="$(mktemp -d)"
COOKIE_JAR="$WORKDIR/cookies.txt"
PAGE="$WORKDIR/page.html"
trap 'rm -rf "$WORKDIR"' EXIT

fail() {
    printf '[FAIL] %s\n' "$*" >&2
    exit 1
}

pass() {
    printf '[PASS] %s\n' "$*"
}

get_csrf() {
    python3 - "$PAGE" <<'PY'
import re
import sys
html = open(sys.argv[1], encoding="utf-8").read()
match = re.search(r'<input[^>]*name="_token"[^>]*value="([^"]+)"', html)
if not match:
    raise SystemExit("CSRF token not found")
print(match.group(1))
PY
}

curl -fsS -c "$COOKIE_JAR" -b "$COOKIE_JAR" "$BASE_URL/login" -o "$PAGE"
grep -q 'LOGIN' "$PAGE" || fail "Login page content was not rendered"
pass "GET /login"

TOKEN="$(get_csrf)"
STATUS="$(curl -sS -c "$COOKIE_JAR" -b "$COOKIE_JAR" -o /dev/null -w '%{http_code}' \
    -X POST "$BASE_URL/login" \
    --data-urlencode "_token=$TOKEN" \
    --data-urlencode 'name=altered-user-does-not-exist' \
    --data-urlencode 'password=invalid')"
[[ "$STATUS" == "302" ]] || fail "Unknown username POST returned HTTP $STATUS, expected 302"

curl -fsS -c "$COOKIE_JAR" -b "$COOKIE_JAR" "$BASE_URL/login" -o "$PAGE"
grep -q 'Invalid Username' "$PAGE" || fail "Unknown username message missing"
pass "Username enumeration: unknown username"

TOKEN="$(get_csrf)"
STATUS="$(curl -sS -c "$COOKIE_JAR" -b "$COOKIE_JAR" -o /dev/null -w '%{http_code}' \
    -X POST "$BASE_URL/login" \
    --data-urlencode "_token=$TOKEN" \
    --data-urlencode 'name=admin' \
    --data-urlencode 'password=definitely-wrong')"
[[ "$STATUS" == "302" ]] || fail "Known username POST returned HTTP $STATUS, expected 302"

curl -fsS -c "$COOKIE_JAR" -b "$COOKIE_JAR" "$BASE_URL/login" -o "$PAGE"
grep -q 'Invalid Password' "$PAGE" || fail "Known username password message missing"
pass "Username enumeration: known username"

curl -fsS -c "$COOKIE_JAR" -b "$COOKIE_JAR" "$BASE_URL/reset" -o "$PAGE"
TOKEN="$(get_csrf)"
STATUS="$(curl -sS -c "$COOKIE_JAR" -b "$COOKIE_JAR" -o /dev/null -w '%{http_code}' \
    -X POST "$BASE_URL/reset" \
    --data-urlencode "_token=$TOKEN" \
    --data-urlencode 'name=admin')"
[[ "$STATUS" == "302" ]] || fail "Reset request returned HTTP $STATUS, expected 302"

curl -fsS -c "$COOKIE_JAR" -b "$COOKIE_JAR" "$BASE_URL/reset" -o "$PAGE"
grep -q 'four-digit PIN has been sent' "$PAGE" || fail "Reset request did not establish a session PIN"
pass "Password reset request stores session-bound PIN"

BODY="$(curl -sS -c "$COOKIE_JAR" -b "$COOKIE_JAR" \
    -X POST "$BASE_URL/api/resettoken" \
    --data-urlencode 'name=wrong-session-user' \
    --data-urlencode 'pin=0000')"
grep -q 'Invalid Pincode' <<<"$BODY" || fail "PIN endpoint did not return its session-bound invalid-PIN response"
pass "PIN endpoint preserves the Laravel session and matches the observed CSRF-exempt request"

RATE_LIMIT_IP="198.51.100.20"
for attempt in $(seq 1 61); do
    STATUS="$(curl -sS -c "$COOKIE_JAR" -b "$COOKIE_JAR" -o /dev/null -w '%{http_code}' \
        -H "X-Forwarded-For: $RATE_LIMIT_IP" \
        -X POST "$BASE_URL/api/resettoken" \
        --data-urlencode 'name=wrong-session-user' \
        --data-urlencode 'pin=0000')"
    if [[ "$attempt" -le 60 ]]; then
        [[ "$STATUS" == "200" ]] || fail "Same-IP request $attempt returned HTTP $STATUS, expected 200"
    else
        [[ "$STATUS" == "429" ]] || fail "Same-IP request 61 returned HTTP $STATUS, expected 429"
    fi
done
pass "The 60-request per-IP limit is enforced"

STATUS="$(curl -sS -c "$COOKIE_JAR" -b "$COOKIE_JAR" -o /dev/null -w '%{http_code}' \
    -H 'X-Forwarded-For: 198.51.100.21' \
    -X POST "$BASE_URL/api/resettoken" \
    --data-urlencode 'name=wrong-session-user' \
    --data-urlencode 'pin=0000')"
[[ "$STATUS" == "200" ]] || fail "Rotating X-Forwarded-For returned HTTP $STATUS, expected 200"
pass "Changing X-Forwarded-For resets the per-IP rate-limit bucket"
