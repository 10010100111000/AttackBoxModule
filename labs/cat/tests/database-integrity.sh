#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
db=/databases/cat.db

assert_count() {
  local query="$1" expected="$2" label="$3" actual
  actual="$(docker exec "$container" sqlite3 "$db" "$query")"
  if [ "$actual" != "$expected" ]; then
    echo "Cat database invariant failed: $label expected $expected, got $actual" >&2
    exit 1
  fi
}

assert_count "SELECT COUNT(*) FROM users;" 11 "seeded users"
assert_count "SELECT COUNT(*) FROM accepted_cats;" 3 "accepted cats"
assert_count "SELECT COUNT(*) FROM cats;" 0 "fresh submission queue"
assert_count "SELECT COUNT(*) FROM users WHERE username='0xdf';" 1 "original reference account"
echo "PASS: Cat SQLite seed accounts and accepted-cat data exist; player submission queue starts empty."
