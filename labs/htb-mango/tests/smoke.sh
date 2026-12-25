#!/bin/bash
set -euo pipefail

http_target="${1:-http://127.0.0.1:18080}"
https_target="${2:-https://127.0.0.1:18443}"

test "$(curl -sS -o /dev/null -w '%{http_code}' "$http_target/")" = "403"

curl -fsS -H 'Host: order.ttp' "$http_target/" | grep -q 'Welcome Back!'
curl -fsS -H 'Host: order.ttp' "$http_target/" | grep -q 'form-field animation a3'
curl -fsS -H 'Host: order.ttp' "$http_target/" | grep -q 'form-field animation a4'
curl -fsS -H 'Host: order.ttp' "$http_target/vendor/composer/installed.json" | python3 -c 'import json,sys; data=json.load(sys.stdin); packages=data if isinstance(data,list) else data.get("packages",[]); versions={p.get("name"):p.get("version") for p in packages}; assert versions.get("mongodb/mongodb")=="1.5.1"; assert versions.get("alcaeus/mongo-php-adapter")=="1.1.9"; assert versions.get("psr/log")=="1.1.0"'

curl -kfsS -H 'Host: mango.ttp' "$https_target/" | grep -q 'Mango'
curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -q 'Startup Density'
curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -q '/assets/analytics.js'
curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -q 'startup-pie'
curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -q 'chart-year'
curl -kfsS -H 'Host: m.ttp' "$https_target/analytics.php" | grep -q '/assets/analytics.js'
curl -kfsS -H 'Host: m.ttp' "$https_target/assets/analytics.js" | grep -q 'renderChart'
curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -q '265.6'
curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -q '284.8'
! curl -kfsS -H 'Host: mango.ttp' "$https_target/analytics.php" | grep -Eiq 'cdn\.flexmonster\.com|codepen\.key|codepen\.io'
! curl -kfsS -H 'Host: m.ttp' "$https_target/assets/analytics.js" | grep -Eiq 'cdn\.flexmonster\.com|codepen\.key|codepen\.io'

curl -kfsS -H 'Host: order.ttp' "$https_target/" | grep -q 'Search Results: 0 results found'

echo "Mango HTTP/HTTPS, Composer disclosure, and local analytics smoke passed"
