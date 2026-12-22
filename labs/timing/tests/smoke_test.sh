#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8080}"
tmp_file="$(mktemp)"
trap 'rm -f "$tmp_file"' EXIT

curl -fsSL "${BASE_URL}/index.php" | grep 'Simple WebApp' >/dev/null
curl -fsS "${BASE_URL}/login.php" | grep 'Forgot Password?' >/dev/null
curl -fsS "${BASE_URL}/footer.php" | grep 'Contacts' >/dev/null
curl -fsS "${BASE_URL}/css/bootstrap.min.css" | grep 'Bootstrap v3.4.1' >/dev/null
curl -fsS "${BASE_URL}/css/bootstrap.min.css" | grep 'data:font/woff2' >/dev/null
curl -fsS "${BASE_URL}/css/login.css" | grep '#formContent' >/dev/null
curl -fsS "${BASE_URL}/js/jquery.min.js" | grep 'jQuery v3.5.1' >/dev/null
curl -fsS "${BASE_URL}/js/bootstrap.min.js" | grep 'Bootstrap v3.4.1' >/dev/null
curl -fsS "${BASE_URL}/js/profile.js" | grep 'updateProfile' >/dev/null
curl -fsS "${BASE_URL}/js/avatar_uploader.js" | grep 'doUpload' >/dev/null
curl -fsS -o "$tmp_file" "${BASE_URL}/image.php?img=images/user-icon.png"
head -c 8 "$tmp_file" | grep -q 'PNG'
curl -fsS -o "$tmp_file" "${BASE_URL}/image.php?img=images/background.jpg"
od -An -tx1 -N3 "$tmp_file" | grep 'ff d8 ff' >/dev/null
echo "smoke_test passed"
