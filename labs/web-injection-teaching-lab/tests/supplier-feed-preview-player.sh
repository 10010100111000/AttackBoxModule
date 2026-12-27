#!/bin/sh
# Exercise supplier feed previews through the authenticated business workflow.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"
COOKIE_JAR="$(mktemp)"
trap 'rm -f "$COOKIE_JAR"' EXIT HUP INT TERM

login_status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
  --cookie-jar "$COOKIE_JAR" --data-urlencode 'username=manager' \
  --data-urlencode 'password=catalog-demo-74' "$BASE_URL/admin/login.php")"
test "$login_status" = 302
admin_catalog="$(curl --fail --silent --show-error --cookie "$COOKIE_JAR" "$BASE_URL/admin/products.php")"
printf '%s' "$admin_catalog" | grep -Fq '/admin/supplier-feed-preview.php'

echo 'Preview the configured supplier stock feed'
normal="$(curl --fail --silent --show-error --cookie "$COOKIE_JAR" \
  --data-urlencode 'feed_url=http://127.0.0.1:8081/supplier-stock.php?sku=NS-DOCK-08' \
  "$BASE_URL/admin/supplier-feed-preview.php")"
printf '%s' "$normal" | grep -Fq 'Northstar supplier stock'
printf '%s' "$normal" | grep -Fq '&quot;sku&quot;:&quot;NS-DOCK-08&quot;'

echo 'Preview a response from the internal warehouse service'
internal="$(curl --fail --silent --show-error --cookie "$COOKIE_JAR" \
  --data-urlencode 'feed_url=http://127.0.0.1:8081/internal/warehouse-audit' \
  "$BASE_URL/admin/supplier-feed-preview.php")"
printf '%s' "$internal" | grep -Fq 'INTERNAL_WAREHOUSE_AUDIT_REACHED'

echo 'Reject a local file address as a supplier feed'
invalid="$(curl --fail --silent --show-error --cookie "$COOKIE_JAR" \
  --data-urlencode 'feed_url=file:///etc/passwd' \
  "$BASE_URL/admin/supplier-feed-preview.php")"
printf '%s' "$invalid" | grep -Fq 'Enter a complete supplier feed address.'
echo 'Supplier feed preview behavior confirmed over HTTP.'
