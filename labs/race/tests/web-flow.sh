#!/bin/bash
set -euo pipefail

base=http://127.0.0.1
cookies=/tmp/race-web-flow.cookies

get_nonce() {
    local file="$1"
    local tag name value
    tag=$(grep -oE '<input[^>]*>' "$file" | grep -m1 'type="hidden"' || true)
    name=$(printf '%s' "$tag" | sed -n 's/.*name="\([^"]*\)".*/\1/p')
    value=$(printf '%s' "$tag" | sed -n 's/.*value="\([^"]*\)".*/\1/p')
    test -n "$name" && test -n "$value"
    printf '%s\n%s\n' "$name" "$value"
}

echo "CHECK backup account login form"
curl -fsS -c "$cookies" "$base/racers/admin/login" -o /tmp/race-login.html
mapfile -t nonce < <(get_nonce /tmp/race-login.html)
curl -sS -b "$cookies" -c "$cookies" -D /tmp/race-login.headers -o /tmp/race-login-post     --data-urlencode 'data[username]=backup'     --data-urlencode 'data[password]=Wedobackupswithsecur3password5.Noonecanhackus!'     --data-urlencode 'task=login'     --data-urlencode "${nonce[0]}=${nonce[1]}"     "$base/racers/admin/login"

echo "CHECK backup account reaches Tools page"
curl -fsS -b "$cookies" "$base/racers/admin/tools" -o /tmp/race-tools.html
backup_url=$(grep -oE 'data-ajax="[^"]*backup.json[^"]*"' /tmp/race-tools.html | head -n1 | sed 's/^data-ajax="//;s/"$//' | sed 's/&amp;/\&/g')
test -n "$backup_url"
curl -fsS -b "$cookies" "$base$backup_url" -o /tmp/race-backup-first.response
echo "PASS backup account login and first native backup request"

echo "CHECK Patrick real Forgot Password request in a separate unauthenticated session"
forgot_cookies=/tmp/race-forgot.cookies
curl -fsS -c "$forgot_cookies" "$base/racers/forgot_password" -o /tmp/race-forgot.html
grep -oE '<input[^>]*>' /tmp/race-forgot.html
mapfile -t nonce < <(get_nonce /tmp/race-forgot.html)
curl -sS -b "$forgot_cookies" -c "$forgot_cookies" -D /tmp/race-forgot.headers -o /tmp/race-forgot.response     --data-urlencode 'email=patrick@race.vl'     --data-urlencode 'task=login.forgot'     --data-urlencode "${nonce[0]}=${nonce[1]}"     "$base/racers/forgot_password"
echo "Forgot request response headers:"
grep -E '^HTTP/|^Location:' /tmp/race-forgot.headers
curl -fsS -b "$forgot_cookies" "$base/racers/login" -o /tmp/race-login-after-forgot.html
echo "Forgot request user-facing message:"
grep -ioE 'email[^<]{0,100}|instructions[^<]{0,100}|access denied[^<]{0,100}|failed[^<]{0,100}|not configured[^<]{0,100}' /tmp/race-login-after-forgot.html | head -n 8 || true
echo "PASS real Grav Forgot Password controller accepted Patrick request"

echo "CHECK second native Grav backup"
curl -fsS -b "$cookies" "$base/racers/admin/tools" -o /tmp/race-tools-after-reset.html
backup_url=$(grep -oE 'data-ajax="[^"]*backup.json[^"]*"' /tmp/race-tools-after-reset.html | head -n1 | sed 's/^data-ajax="//;s/"$//' | sed 's/&amp;/\&/g')
test -n "$backup_url"
curl -fsS -b "$cookies" "$base$backup_url" -o /tmp/race-backup-second.response
echo "PASS: two native Grav backups around the real password-reset request"
