#!/bin/sh
# External HTTP contract for stored staff-side HTML and customer order IDOR.
# This HTTP check verifies stored markup; browser execution is a separate check.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"
STAFF="$(mktemp)"
TAYLOR="$(mktemp)"
MORGAN="$(mktemp)"
trap 'rm -f "$STAFF" "$TAYLOR" "$MORGAN"' EXIT HUP INT TERM

echo 'Support message is stored via the normal anonymous intake workflow'
marker='northstar-xss-teaching'
html="<img src=x onerror=console.log('$marker')>"
posted="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  --data-urlencode 'email=reader@example.test' \
  --data-urlencode 'subject=Delivery markup check' \
  --data-urlencode "message=$html" "$BASE_URL/support.php")"
test "$posted" = 302
staff_login="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  --cookie-jar "$STAFF" --data-urlencode 'username=manager' \
  --data-urlencode 'password=catalog-demo-74' "$BASE_URL/admin/login.php")"
test "$staff_login" = 302
queue="$(curl --fail --silent --show-error --cookie "$STAFF" "$BASE_URL/admin/support-queue.php")"
printf '%s' "$queue" | grep -Fq "$html"
# An ordinary formatting element exercises the same raw-HTML boundary.
formatted="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  --data-urlencode 'email=reader@example.test' \
  --data-urlencode 'subject=Formatted support note' \
  --data-urlencode 'message=<strong>review-marker</strong>' "$BASE_URL/support.php")"
test "$formatted" = 302
formatted_queue="$(curl --fail --silent --show-error --cookie "$STAFF" "$BASE_URL/admin/support-queue.php")"
printf '%s' "$formatted_queue" | grep -Fq '<strong>review-marker</strong>'
# This establishes unescaped markup in the response, NOT browser JavaScript execution.

echo 'Compare order detail results across two authenticated customer sessions'
taylor_login="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  --cookie-jar "$TAYLOR" --data-urlencode 'email=taylor@example.test' \
  --data-urlencode 'password=northstar2026' "$BASE_URL/account/login.php")"
test "$taylor_login" = 302
morgan_login="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  --cookie-jar "$MORGAN" --data-urlencode 'email=morgan@example.test' \
  --data-urlencode 'password=warehouse2026' "$BASE_URL/account/login.php")"
test "$morgan_login" = 302

own="$(curl --fail --silent --show-error --cookie "$TAYLOR" \
  --get --data-urlencode 'order=NS-ORD-2026-1042' "$BASE_URL/account/order-detail.php")"
printf '%s' "$own" | grep -Fq 'Taylor Reed'
other="$(curl --fail --silent --show-error --cookie "$TAYLOR" \
  --get --data-urlencode 'order=NS-ORD-2026-1043' "$BASE_URL/account/order-detail.php")"
printf '%s' "$other" | grep -Fq 'Morgan Lee'
printf '%s' "$other" | grep -Fq '$89.00'
morgan="$(curl --fail --silent --show-error --cookie "$MORGAN" \
  --get --data-urlencode 'order=NS-ORD-2026-1043' "$BASE_URL/account/order-detail.php")"
printf '%s' "$morgan" | grep -Fq 'Morgan Lee'
anonymous="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  "$BASE_URL/account/order-detail.php?order=NS-ORD-2026-1043")"
test "$anonymous" = 302
echo 'Stored HTML response and cross-account order read observed over HTTP.'
