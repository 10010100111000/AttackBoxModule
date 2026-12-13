#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

docker exec -i "$container" python3 - <<'PY'
import os
import sqlite3
import urllib.parse
import urllib.request
from urllib.parse import parse_qs, urlsplit

db = "/var/lib/editorial/submissions.sqlite3"
assert not os.path.exists(db), "Editorial submissions database should be lazy-created"

fields = {
    "bookname": "Database integrity sample",
    "description": "A normal public submission used by the database contract.",
    "why": "Verify that the submission workflow persists and cleans up a record.",
    "email": "database-integrity@example.test",
    "phone": "555-0100",
}
request = urllib.request.Request(
    "http://127.0.0.1/upload",
    data=urllib.parse.urlencode(fields).encode(),
    headers={"Content-Type": "application/x-www-form-urlencoded"},
)
with urllib.request.urlopen(request, timeout=20) as response:
    body = response.read().decode("utf-8", "replace")
    final_url = response.geturl()

receipt = parse_qs(urlsplit(final_url).query).get("receipt", [None])[0]
assert receipt, f"normal submission did not redirect to a receipt page: {final_url}"
assert "Database integrity sample" in body, "submission status page did not render the saved submission"

connection = sqlite3.connect(db)
count = connection.execute("SELECT COUNT(*) FROM submissions").fetchone()[0]
assert count == 1, f"expected one persisted test submission, found {count}"
connection.execute("DELETE FROM submissions")
connection.commit()
remaining = connection.execute("SELECT COUNT(*) FROM submissions").fetchone()[0]
connection.close()
assert remaining == 0, f"submission cleanup left {remaining} rows"

for suffix in ("", "-wal", "-shm"):
    path = db + suffix
    if os.path.exists(path):
        os.remove(path)
print("PASS: Editorial creates its SQLite store on first valid submission; the fresh queue is empty.")
PY
