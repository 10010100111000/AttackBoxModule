#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
db=/home/app/instance/database.db

assert_count() {
  local query="$1" expected="$2" label="$3" actual
  actual="$(docker exec "$container" sqlite3 "$db" "$query")"
  if [ "$actual" != "$expected" ]; then
    echo "Chemistry database invariant failed: $label expected $expected, got $actual" >&2
    exit 1
  fi
}

assert_count "SELECT COUNT(*) FROM user;" 15 "seeded user accounts"
assert_count "SELECT COUNT(*) FROM structure;" 0 "fresh CIF upload queue"
assert_count "SELECT COUNT(*) FROM user WHERE username='rosa';" 1 "rosa credential-recovery account"
echo "PASS: Chemistry SQLite accounts are seeded and user-uploaded structures start empty."
