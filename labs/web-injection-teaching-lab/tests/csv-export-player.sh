#!/bin/sh
# External HTTP contract for the support team's downloadable request report.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"
COOKIE_JAR="$(mktemp)"
HEADERS="$(mktemp)"
CSV_FILE="$(mktemp)"
trap 'rm -f "$COOKIE_JAR" "$HEADERS" "$CSV_FILE"' EXIT HUP INT TERM

echo 'Submit a support request and export the team report'
formula_subject='=1+1'
posted="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  --data-urlencode 'email=spreadsheet-reader@example.test' \
  --data-urlencode 'order_number=NS-ORD-2026-1042' \
  --data-urlencode "subject=$formula_subject" \
  --data-urlencode 'message=Please include this order in the weekly review.' \
  "$BASE_URL/support.php")"
test "$posted" = '302'

staff_login="$(curl --silent --show-error -o /dev/null -w '%{http_code}' \
  --cookie-jar "$COOKIE_JAR" --data-urlencode 'username=manager' \
  --data-urlencode 'password=catalog-demo-74' "$BASE_URL/admin/login.php")"
test "$staff_login" = '302'

curl --fail --silent --show-error --cookie "$COOKIE_JAR" \
  --dump-header "$HEADERS" --output "$CSV_FILE" \
  "$BASE_URL/admin/support-queue.php?download=csv"
grep -qi '^Content-Type: text/csv' "$HEADERS"
grep -Fq 'support-requests.csv' "$HEADERS"
grep -Fq "$formula_subject" "$CSV_FILE"
grep -Fq 'spreadsheet-reader@example.test' "$CSV_FILE"
echo 'The authenticated support export includes submitted ticket fields in CSV format.'
