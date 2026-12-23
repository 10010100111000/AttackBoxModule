#!/bin/bash
set -euo pipefail
target="${1:-http://127.0.0.1:8080}"
staging_host="staging-order.mango.ttp"
test "$(curl -sS -o /dev/null -w '%{http_code}' "$target/")" = "403"
curl -fsS -H "Host: $staging_host" "$target/" | grep -q 'Welcome Back!'
curl -fsS -H "Host: $staging_host" "$target/vendor/composer/installed.json" | grep -q 'mongodb/mongodb'
echo "Mango HTTP smoke passed"
