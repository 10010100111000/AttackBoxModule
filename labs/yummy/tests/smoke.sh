#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"
COOKIE_JAR="$(mktemp)"
curl_yummy() { curl "$@"; }
trap 'rm -f "$COOKIE_JAR"' EXIT

# The target must work through its assigned IP without a custom Host mapping.
direct_code="$(curl -sS -o /dev/null -w '%{http_code}' "$BASE_URL/")"
test "$direct_code" = "200"

for path in / /about /menu /reservation /blog /blog/story /contact /healthz; do
  curl_yummy -fsS "$BASE_URL$path" >/dev/null
done

email="smoke-$(date +%s)@example.test"
password="YummySmokePass!2026"

register_code="$(curl_yummy -sS -o /tmp/yummy-register.json -w '%{http_code}' \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"$email\",\"password\":\"$password\"}" \
  "$BASE_URL/register")"
test "$register_code" = "201"

login_code="$(curl_yummy -sS -o /tmp/yummy-login.json -w '%{http_code}' \
  -c "$COOKIE_JAR" -b "$COOKIE_JAR" \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"$email\",\"password\":\"$password\"}" \
  "$BASE_URL/login")"
test "$login_code" = "200"

curl_yummy -fsS -b "$COOKIE_JAR" "$BASE_URL/dashboard" | grep -q "My reservations"

curl_yummy -fsS -X POST "$BASE_URL/book" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'name=Smoke Guest' \
  --data-urlencode "email=$email" \
  --data-urlencode 'phone=555-0199' \
  --data-urlencode 'date=2026-12-20' \
  --data-urlencode 'time=18:30' \
  --data-urlencode 'people=2' \
  --data-urlencode 'message=Automated booking smoke test' >/dev/null

dashboard="$(curl_yummy -fsS -b "$COOKIE_JAR" "$BASE_URL/dashboard")"
printf '%s' "$dashboard" | grep -q 'Smoke Guest'
appointment_id="$(printf '%s' "$dashboard" | grep -oE '/reminder/[0-9]+' | head -n 1 | cut -d/ -f3)"
test -n "$appointment_id"
calendar="$(curl_yummy -fsSL -b "$COOKIE_JAR" -c "$COOKIE_JAR" "$BASE_URL/reminder/$appointment_id")"
printf '%s' "$calendar" | grep -q 'BEGIN:VCALENDAR'
printf '%s' "$calendar" | grep -q 'END:VCALENDAR'

curl_yummy -fsS -X POST "$BASE_URL/blog/comment" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'name=Smoke Commenter' \
  --data-urlencode 'email=smoke-comment@example.test' \
  --data-urlencode 'message=Automated journal comment smoke test' >/dev/null

curl_yummy -fsS "$BASE_URL/blog/story" | grep -q 'Automated journal comment smoke test'

curl_yummy -fsS -X POST "$BASE_URL/contact" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'name=Smoke Contact' \
  --data-urlencode 'email=smoke-contact@example.test' \
  --data-urlencode 'phone=555-0198' \
  --data-urlencode 'message=Automated contact form smoke test' >/dev/null

admin_code="$(curl_yummy -sS -o /dev/null -w '%{http_code}' "$BASE_URL/admindashboard")"
test "$admin_code" = "302"

echo "Yummy normal-business smoke checks passed."
