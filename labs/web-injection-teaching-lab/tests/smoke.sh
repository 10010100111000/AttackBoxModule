#!/bin/sh
set -eu

BASE_URL="${BASE_URL:-http://127.0.0.1}"
COOKIE_JAR="$(mktemp)"
trap 'rm -f "$COOKIE_JAR"' EXIT

echo 'Checking health endpoint'
curl --fail --silent --show-error "$BASE_URL/health.php" | grep -qx 'ok'
echo 'Checking product catalog'
curl --fail --silent --show-error "$BASE_URL/" | grep -q 'Northstar Supply'
echo 'Checking product detail'
curl --fail --silent --show-error "$BASE_URL/product.php?id=1" | grep -q 'USB-C Docking Station'
echo 'Checking promotions'
curl --fail --silent --show-error "$BASE_URL/coupon.php" | grep -q 'Apply a promotion'
echo 'Checking document library'
curl --fail --silent --show-error "$BASE_URL/documents.php" | grep -q 'Shipping policy'
echo 'Checking help center'
curl --fail --silent --show-error "$BASE_URL/help.php" | grep -q 'Shipping and delivery'

coupon_response="$(curl --fail --silent --show-error --data 'code=NORTHSTAR10' "$BASE_URL/coupon.php")"
printf '%s' "$coupon_response" | grep -q 'Northstar promotion applied'

if [ -n "${SMOKE_IMAGE:-}" ]; then
    login_status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
        --cookie "$COOKIE_JAR" --cookie-jar "$COOKIE_JAR" \
        --data 'username=manager&password=catalog-demo-74' "$BASE_URL/admin/login.php")"
    test "$login_status" = "302"

    upload_status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
        --cookie "$COOKIE_JAR" --cookie-jar "$COOKIE_JAR" \
        --form 'name=CI Smoke Product' \
        --form 'sku=CI-SMOKE-001' \
        --form 'category=Accessories' \
        --form 'price=1.00' \
        --form 'description=Image processing smoke test' \
        --form "image=@${SMOKE_IMAGE};filename=smoke.png" \
        "$BASE_URL/admin/product-edit.php")"
    test "$upload_status" = "302"
    curl --fail --silent --show-error "$BASE_URL/uploads/thumbs/7-smoke.png" --output /dev/null
fi

echo "PHP lab application smoke checks passed."
