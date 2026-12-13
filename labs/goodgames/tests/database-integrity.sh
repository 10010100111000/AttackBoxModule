#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

docker exec -i "$container" python - <<'PY'
import sqlite3

connection = sqlite3.connect("/data/goodgames.sqlite3")
checks = {
    "user": 2,
    "contact_requests": 0,
    "blog_comments": 0,
}
for table, expected in checks.items():
    actual = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    assert actual == expected, f"{table}: expected {expected} rows, found {actual}"
users = {row[0] for row in connection.execute("SELECT username FROM user")}
assert users == {"admin", "james"}, f"unexpected seeded accounts: {sorted(users)}"
connection.close()
print("GoodGames database invariants passed: admin/member accounts exist; visitor submissions start empty.")
PY
