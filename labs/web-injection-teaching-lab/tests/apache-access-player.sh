#!/bin/sh
# Externally observable Apache authorization and CGI handler behaviors.
# Must run after normal business smoke has uploaded its two image fixtures,
# and before the fixed-vhost regression replaces the vulnerable config.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"

echo 'Verify CGI status handler bypass using the ordinary uploaded supplier preview'
direct_status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' "$BASE_URL/server-status?auto")"
test "$direct_status" = 403
cgi_status="$(curl --fail --silent --show-error --get \
    --data-urlencode 'return_to=/uploads/previews/3-supplier-label.preview' \
    --data-urlencode 'renderer_type=server-status' \
    "$BASE_URL/cgi-bin/supplier-label-preview.cgi")"
printf '%s' "$cgi_status" | grep -Fq 'Apache Server Status'

echo 'Verify ordinary product specification download'
public_spec="$(curl --fail --silent --show-error "$BASE_URL/product-files/public/NS-DOCK-08-spec.txt")"
printf '%s' "$public_spec" | grep -Fq 'Northstar USB-C Docking Station'

echo 'Verify private supplier pricing leaks through the legacy Location rule'
private_spec="$(curl --fail --silent --show-error "$BASE_URL/product-files/private/supplier-pricing.txt")"
printf '%s' "$private_spec" | grep -Fq 'Negotiated unit cost: USD 41.20'

echo 'Verify the uploaded supplier label remains static without CGI handler metadata'
static_label="$(curl --fail --silent --show-error "$BASE_URL/uploads/previews/3-supplier-label.preview")"
printf '%s' "$static_label" | grep -Fq '<?php'
if printf '%s' "$static_label" | grep -Fq 'APACHE_HANDLER'; then
    echo 'Unexpected direct PHP execution of static supplier label' >&2
    exit 1
fi

echo 'Verify legacy CGI metadata makes the uploaded label execute as PHP'
executed_label="$(curl --fail --silent --show-error --get \
    --data-urlencode 'return_to=/uploads/previews/3-supplier-label.preview' \
    --data-urlencode 'renderer_type=application/x-httpd-php' \
    "$BASE_URL/cgi-bin/supplier-label-preview.cgi")"
printf '%s' "$executed_label" | grep -Fq 'APACHE_HANDLER'

echo 'Verify CGI handler metadata can bypass server-status location access'
cgi_status="$(curl --fail --silent --show-error --get \
    --data-urlencode 'return_to=/uploads/previews/3-supplier-label.preview' \
    --data-urlencode 'renderer_type=server-status' \
    "$BASE_URL/cgi-bin/supplier-label-preview.cgi")"
printf '%s' "$cgi_status" | grep -Fq 'Apache Server Status'
echo 'Apache public/private file access and CGI handler boundary verified over HTTP.'
