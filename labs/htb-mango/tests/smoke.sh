#!/bin/bash
set -euo pipefail

http_target="${1:-http://127.0.0.1:18080}"
https_target="${2:-https://127.0.0.1:18443}"

test "$(curl -sS -o /dev/null -w '%{http_code}' "$http_target/")" = "403"

curl -fsS -H 'Host: staging-order.mango.ttp' "$http_target/" | grep -q 'Welcome Back!'
curl -fsS -H 'Host: staging-order.mango.ttp' "$http_target/vendor/composer/installed.json" | python3 -c 'import json,sys; data=json.load(sys.stdin); packages=data if isinstance(data,list) else data.get("packages",[]); assert any(p.get("name")=="mongodb/mongodb" and p.get("version")=="1.5.1" for p in packages)' 

curl -kfsS -H 'Host: mango.ttp' "$https_target/" | grep -q 'Mango'
curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -q 'Startup Density'
curl -kfsS -H 'Host: staging-order.mango.ttp' "$https_target/" | grep -q 'Search Results: 0 results found'

echo "Mango HTTP/HTTPS smoke passed"
