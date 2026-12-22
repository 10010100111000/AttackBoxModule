#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8080}"
tmp_file="$(mktemp)"
trap 'rm -f "$tmp_file"' EXIT

curl -fsSL "${BASE_URL}/index.php" | grep 'Simple WebApp' >/dev/null
curl -fsS "${BASE_URL}/login.php" | grep 'Forgot Password?' >/dev/null
curl -fsS "${BASE_URL}/footer.php" | grep 'Simple WebApp' >/dev/null
curl -fsS "${BASE_URL}/css/bootstrap.min.css" | grep 'Bootstrap v3.3.7' >/dev/null
curl -fsS "${BASE_URL}/css/login.css" | grep '#formContent' >/dev/null
curl -fsS "${BASE_URL}/js/jquery.min.js" | grep 'jQuery v3.6.0' >/dev/null
curl -fsS "${BASE_URL}/js/bootstrap.min.js" | grep 'Bootstrap v3.3.7' >/dev/null
curl -fsS "${BASE_URL}/css/style.css" | grep 'navbar' >/dev/null
curl -fsS "${BASE_URL}/css/style.css" | grep 'Glyphicons Halflings' >/dev/null
curl -fsS "${BASE_URL}/js/profile.js" | grep 'updateProfile' >/dev/null
curl -fsS "${BASE_URL}/js/avatar_uploader.js" | grep 'doUpload' >/dev/null
curl -fsS -o "$tmp_file" "${BASE_URL}/image.php?img=images/user-icon.png"
head -c 8 "$tmp_file" | grep -q 'PNG'
echo "smoke_test passed"
