#!/bin/bash
set -euo pipefail

target="${1:-http://127.0.0.1:18080}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
web_flag="$(python3 -c 'import json; print(json.load(open("labs/htb-mango/flags/releases/1.0.0.json"))["flags"]["web"])')"

login_and_check() {
    local username="$1"
    local password="$2"
    local expected="$3"
    local jar="$tmp/$username.cookies"

    local status
    status="$(curl -sS -D "$tmp/$username.headers" -o "$tmp/$username.login" -w '%{http_code}' \
        -c "$jar" -b "$jar" \
        -H 'Host: staging-order.mango.ttp' \
        --data-urlencode "username=$username" \
        --data-urlencode "password=$password" \
        --data-urlencode 'login=login' \
        "$target/")"

    test "$status" = "302"
    grep -qi '^Location: home.php' "$tmp/$username.headers"

    curl -fsS -b "$jar" -H 'Host: staging-order.mango.ttp' \
        "$target/home.php" > "$tmp/$username.home"

    grep -q 'Under Plantation' "$tmp/$username.home"
    if [[ "$expected" == "web-flag" ]]; then
        grep -Fq "$web_flag" "$tmp/$username.home"
    else
        ! grep -Fq "$web_flag" "$tmp/$username.home"
    fi
}

login_and_check "mango" 'h3mXK8RhU~f{]f5H' "no-web-flag"
login_and_check "admin" 't9KcS3>!0B#2' "web-flag"

echo "Mango normal authentication and session flow passed"
