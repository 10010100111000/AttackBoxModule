#!/usr/bin/env bash
# Verify the admin Web preview opens a native internal SSH2 stream.
set -euo pipefail
host='Host: file.era.test'
base='http://127.0.0.1'
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT
curl -fsS -H "$host" -d 'username=erawebci&password=CiPass123' "$base/register.php" >/dev/null
curl -fsS -H "$host" -c "$temp/member.cookie" -b "$temp/member.cookie" \
 -d 'username=erawebci&password=CiPass123' "$base/login.php" >/dev/null
curl -fsS -H "$host" -b "$temp/member.cookie" \
 --data-urlencode 'username=admin_ef01cab31aa' \
 --data-urlencode 'new_answer1=webci-school' \
 --data-urlencode 'new_answer2=webci-pet' \
 --data-urlencode 'new_answer3=webci-city' "$base/reset.php"  | grep -Fq 'Security questions updated'
curl -fsS -H "$host" -c "$temp/admin.cookie" -b "$temp/admin.cookie" \
 --data-urlencode 'username=admin_ef01cab31aa' \
 --data-urlencode 'answer1=webci-school' \
 --data-urlencode 'answer2=webci-pet' \
 --data-urlencode 'answer3=webci-city' "$base/security_login.php" >/dev/null
curl -fsS -H "$host" -b "$temp/admin.cookie" "$base/manage.php" | grep -Fq 'Administration audit'
url='ssh2.exec://eric:america@127.0.0.1:22/whoami #'
code="$(curl -sS -H "$host" -b "$temp/admin.cookie" -o "$temp/preview.txt" -w '%{http_code}' \
 -G --data-urlencode 'id=54' --data-urlencode 'show=true' --data-urlencode "format=$url" "$base/download.php")"
test "$code" = 200
grep -Fq 'Opening:' "$temp/preview.txt"
echo 'PASS: administrator HTTP preview opened a native SSH2 command stream'
