#!/bin/sh
# Four independent public business checks from an external HTTP client.
# No administrator session or docker exec.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"

echo 'Check real guest order query and unrelated email'
normal="$(curl --fail --silent --show-error --get \
  --data-urlencode 'order=NS-ORD-2026-1043' \
  --data-urlencode 'email=nobody@example.test' "$BASE_URL/track-order.php")"
printf '%s' "$normal" | grep -Fq 'No matching order was found for'
reflected_payload='<img src=x onerror=alert(1)>'
reflected="$(curl --fail --silent --show-error --get \
  --data-urlencode "order=$reflected_payload" \
  --data-urlencode 'email=nobody@example.test' "$BASE_URL/track-order.php")"
printf '%s' "$reflected" | grep -Fq "$reflected_payload"
injected="$(curl --fail --silent --show-error --get \
  --data-urlencode 'order=NS-ORD-2026-9999' \
  --data-urlencode "email=nobody@example.test' OR o.order_number = 'NS-ORD-2026-1043' -- -" \
  "$BASE_URL/track-order.php")"
printf '%s' "$injected" | grep -Fq 'NS-ORD-2026-1043'
printf '%s' "$injected" | grep -Fq 'Customer: Morgan Lee'

echo 'Check PHP 7.4 coupon comparison against normal input'
standard="$(curl --fail --silent --show-error \
  --data-urlencode 'code=NORTHSTAR10' "$BASE_URL/coupon.php")"
printf '%s' "$standard" | grep -Fq 'Northstar promotion applied'
legacy="$(curl --fail --silent --show-error \
  --data-urlencode 'code=not-a-real-code' "$BASE_URL/coupon.php")"
printf '%s' "$legacy" | grep -Fq 'Welcome discount applied'

echo 'Check help center include path through real view selection'
ordinary="$(curl --fail --silent --show-error "$BASE_URL/help.php?view=shipping.php")"
ordinary_count="$(printf '%s' "$ordinary" | grep -Fo 'Product information and account services' | wc -l | tr -d '[:space:]')"
test "$ordinary_count" = 1
included="$(curl --fail --silent --show-error --get \
  --data-urlencode 'view=../footer.php' "$BASE_URL/help.php")"
included_count="$(printf '%s' "$included" | grep -Fo 'Product information and account services' | wc -l | tr -d '[:space:]')"
test "$included_count" = 2

echo 'Check SQL boolean conditions in numeric product lookup'
regular_code="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
  "$BASE_URL/product.php?id=1")"
true_code="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
  --get --data-urlencode 'id=1 AND 1=1' "$BASE_URL/product.php")"
false_code="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
  --get --data-urlencode 'id=1 AND 1=2' "$BASE_URL/product.php")"
test "$regular_code" = 200
test "$true_code" = 200
test "$false_code" = 404

echo 'Four standalone public lessons checked through existing business routes.'
