#!/usr/bin/env bash
set -euo pipefail

# Load only inside this short-lived root provisioning helper; service daemons never inherit these secrets.
. /etc/outbound/seed.env

: "${OUTBOUND_TYLER_MAIL_PASSWORD:?seed password is required}"
: "${OUTBOUND_JACOB_MAIL_PASSWORD:?seed password is required}"

login_account() {
  local user="$1"
  local password="$2"
  local cookie_jar login_page headers token status

  cookie_jar="$(mktemp)"
  login_page="$(mktemp)"
  headers="$(mktemp)"
  curl -fsS -c "$cookie_jar" -H 'Host: mail.outbound.test' http://127.0.0.1/ -o "$login_page"
  token="$(grep -oP '"request_token":"\K[^"]+' "$login_page" | head -n1)"
  test -n "$token"

  status="$(
    curl -sS -b "$cookie_jar" -c "$cookie_jar" -D "$headers" -o /dev/null \
      -H 'Host: mail.outbound.test' \
      --data-urlencode "_token=$token" \
      --data-urlencode '_task=login' \
      --data-urlencode '_action=login' \
      --data-urlencode '_timezone=UTC' \
      --data-urlencode '_url=' \
      --data-urlencode "_user=$user" \
      --data-urlencode "_pass=$password" \
      'http://127.0.0.1/?_task=login' \
      -w '%{http_code}'
  )"
  test "$status" = "302"
  grep -qi '^Set-Cookie: roundcube_sessauth=' "$headers"
  rm -f "$cookie_jar" "$login_page" "$headers"
}

login_account tyler "$OUTBOUND_TYLER_MAIL_PASSWORD"
login_account jacob "$OUTBOUND_JACOB_MAIL_PASSWORD"

# Engineering check only: both genuine Roundcube login sessions must exist.
# The player-side chain later discovers and decrypts the Jacob session.
found_tyler=0
found_jacob=0
while IFS= read -r encoded; do
  decoded="$(printf '%s' "$encoded" | base64 -d 2>/dev/null || true)"
  if [[ "$decoded" == *'username|s:5:"tyler"'* ]]; then found_tyler=1; fi
  if [[ "$decoded" == *'username|s:5:"jacob"'* ]]; then found_jacob=1; fi
done < <(mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -N roundcube -e 'SELECT vars FROM session')

test "$found_tyler" = "1"
test "$found_jacob" = "1"

unset OUTBOUND_TYLER_MAIL_PASSWORD OUTBOUND_JACOB_MAIL_PASSWORD OUTBOUND_JACOB_SSH_PASSWORD
