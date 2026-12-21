#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8080}"

curl -fsS "${BASE_URL}/health.php" | grep -q '"status":"ok"'
curl -fsSL "${BASE_URL}/index.php" | grep -q 'Timing'
curl -fsS "${BASE_URL}/login.php" | grep -q '登录'
curl -fsS "${BASE_URL}/assets/style.css" | grep -q 'navbar'
echo "smoke_test passed"
