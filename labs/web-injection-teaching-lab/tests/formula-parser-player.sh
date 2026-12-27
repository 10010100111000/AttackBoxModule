#!/bin/sh
# Compare legacy PHP formula evaluation with the restricted arithmetic parser.
# This is an application behavior question, not evidence of arbitrary RCE.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"
COOKIE_JAR="$(mktemp)"
trap 'rm -f "$COOKIE_JAR"' EXIT HUP INT TERM

login_status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
  --cookie-jar "$COOKIE_JAR" --data-urlencode 'username=manager' \
  --data-urlencode 'password=catalog-demo-74' "$BASE_URL/admin/login.php")"
test "$login_status" = 302

normal="$(curl --fail --silent --show-error --cookie "$COOKIE_JAR" \
  --data-urlencode 'revenue=10000' --data-urlencode 'formula=revenue * 0.05' \
  --data-urlencode 'formula_mode=safe' "$BASE_URL/admin/sales-report.php")"
printf '%s' "$normal" | grep -Fq 'Commission payout:'
printf '%s' "$normal" | grep -Fq '500.00'

legacy="$(curl --fail --silent --show-error --cookie "$COOKIE_JAR" \
  --data-urlencode 'revenue=10000' --data-urlencode 'formula=test(revenue,10000)*100' \
  --data-urlencode 'formula_mode=legacy' "$BASE_URL/admin/sales-report.php")"
printf '%s' "$legacy" | grep -Fq 'Commission payout:'
printf '%s' "$legacy" | grep -Fq '100.00'

safe="$(curl --fail --silent --show-error --cookie "$COOKIE_JAR" \
  --data-urlencode 'revenue=10000' --data-urlencode 'formula=test(revenue,10000)*100' \
  --data-urlencode 'formula_mode=safe' "$BASE_URL/admin/sales-report.php")"
printf '%s' "$safe" | grep -Fq 'The commission formula could not be evaluated.'
echo 'Legacy formula and restricted parser difference observed in genuine report preview.'
