#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

docker exec -i "$container" python3 - <<'PY'
import os
import sqlite3
import urllib.parse
import urllib.request
from urllib.parse import urlsplit

db = "/home/dvir/app/support_state/requests.sqlite3"
directory = os.path.dirname(db)
assert not os.path.exists(db), "Headless support database should be lazy-created"

fields = {
    "fname": "Database",
    "lname": "Contract",
    "email": "database-integrity@example.test",
    "phone": "555-0101",
    "message": "A normal support request for database integrity acceptance.",
}
request = urllib.request.Request(
    "http://127.0.0.1:5000/support",
    data=urllib.parse.urlencode(fields).encode(),
    headers={"Content-Type": "application/x-www-form-urlencoded"},
)
with urllib.request.urlopen(request, timeout=20) as response:
    body = response.read().decode("utf-8", "replace")
    final_url = response.geturl()

assert "/support/status/" in urlsplit(final_url).path, f"support form did not create a status page: {final_url}"
assert "Database Contract" in body, "support status page did not render the submitted request"

connection = sqlite3.connect(db)
count = connection.execute("SELECT COUNT(*) FROM support_requests").fetchone()[0]
assert count == 1, f"expected one persisted support request, found {count}"
connection.execute("DELETE FROM support_requests")
connection.commit()
remaining = connection.execute("SELECT COUNT(*) FROM support_requests").fetchone()[0]
connection.close()
assert remaining == 0, f"support-request cleanup left {remaining} rows"

for suffix in ("", "-wal", "-shm"):
    path = db + suffix
    if os.path.exists(path):
        os.remove(path)
try:
    os.rmdir(directory)
except FileNotFoundError:
    pass
print("PASS: Headless creates its SQLite support store on first normal ticket; the fresh queue is empty.")
PY
