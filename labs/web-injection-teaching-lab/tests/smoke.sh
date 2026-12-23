#!/bin/sh
set -eu

BASE_URL="${BASE_URL:-http://127.0.0.1}"
curl --fail --silent --show-error "$BASE_URL/health.php" | grep -qx 'ok'
curl --fail --silent --show-error "$BASE_URL/" | grep -q 'Northstar Supply'
curl --fail --silent --show-error "$BASE_URL/product.php?id=1" | grep -q 'USB-C Docking Station'
curl --fail --silent --show-error "$BASE_URL/coupon.php" | grep -q 'Apply a promotion'
curl --fail --silent --show-error "$BASE_URL/documents.php" | grep -q 'Shipping policy'
curl --fail --silent --show-error "$BASE_URL/help.php" | grep -q 'Shipping and delivery'
echo "PHP application smoke checks passed."
