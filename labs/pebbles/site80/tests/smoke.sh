#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")/.." && pwd)
port=18095
base="http://127.0.0.1:$port"
php -l "$here/public/index.php" >/dev/null
work=$(mktemp -d)
pid=""
cleanup() {
  if [[ -n "$pid" ]]; then
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  fi
  rm -rf "$work"
}
trap cleanup EXIT

# Test-only account; no credentials are shipped in the target image.
fixture_user=entry-smoke-test
fixture_password=local-test-password
fixture_hash=$(php -r 'echo password_hash($argv[1], PASSWORD_DEFAULT);' "$fixture_password")
PEBBLES_LOGIN_USER="$fixture_user" PEBBLES_LOGIN_HASH="$fixture_hash" \
  php -S "127.0.0.1:$port" -t "$here/public" "$here/tests/router.php" >"$work/php.log" 2>&1 &
pid=$!
for _ in $(seq 1 30); do
  if curl -fsS "$base/" >/dev/null 2>&1; then break; fi
  sleep 0.1
done
page=$(curl -fsS "$base/")
grep -qF '<title>Pebbles</title>' <<<"$page"
grep -qF 'name="username"' <<<"$page"
grep -qF 'name="password"' <<<"$page"
grep -qF 'href="/style.css"' <<<"$page"
css=$(curl -fsS "$base/style.css")
grep -qF '.login-container' <<<"$css"
if grep -qi 'ZoneMinder' <<<"$page"; then echo 'ZoneMinder clue leaked' >&2; exit 1; fi
post=$(curl -fsS -d 'username=admin&password=admin' "$base/")
grep -qF 'Invalid username or password' <<<"$post"
cookies="$work/cookies"
touch "$cookies"
signed_in=$(curl -fsS -L -b "$cookies" -c "$cookies" \
  --data-urlencode "username=$fixture_user" --data-urlencode "password=$fixture_password" "$base/")
grep -qF 'Signed in.' <<<"$signed_in"
persisted=$(curl -fsS -b "$cookies" -c "$cookies" "$base/")
grep -qF 'Signed in.' <<<"$persisted"
signed_out=$(curl -fsS -L -b "$cookies" -c "$cookies" -d 'logout=1' "$base/")
grep -qF 'name="password"' <<<"$signed_out"
after=$(curl -fsS -b "$cookies" "$base/")
if grep -qF 'Signed in.' <<<"$after"; then echo 'Session remained after logout' >&2; exit 1; fi
status=$(curl -s -o /dev/null -w '%{http_code}' "$base/zm/")
test "$status" = 404
echo 'PASS: PHP entry form, CSS, invalid login, configured login, session, logout and isolated routing'
