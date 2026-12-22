#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8080}"

curl -fsSL "${BASE_URL}/index.php" | grep -q 'Simple WebApp'
curl -fsS "${BASE_URL}/login.php" | grep -q 'Sign In'
curl -fsS "${BASE_URL}/footer.php" | grep -q 'Simple WebApp'
curl -fsS "${BASE_URL}/css/bootstrap.min.css" | grep -q 'Bootstrap v3.3.7'
curl -fsS "${BASE_URL}/css/style.css" | grep -q 'navbar'
curl -fsS "${BASE_URL}/css/style.css" | grep -q 'Glyphicons Halflings'
curl -fsS "${BASE_URL}/js/profile.js" | grep -q 'updateProfile'
curl -fsS "${BASE_URL}/image.php?img=images/user-icon.png" | head -c 8 | grep -q 'PNG'
echo "smoke_test passed"
