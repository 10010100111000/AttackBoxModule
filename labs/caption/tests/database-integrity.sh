#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

docker exec -i "$container" python3 - <<'PY'
import sqlite3

connection = sqlite3.connect("/var/lib/caption/portal.db")
expected = {
    "firewalls": 5,
    "routers": 4,
    "audit_events": 4,
    "support_tickets": 0,
}
for table, count in expected.items():
    actual = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    assert actual == count, f"{table}: expected {count} rows, found {actual}"
checkpoint = connection.execute(
    "SELECT COUNT(*) FROM audit_events WHERE action='audit.checkpoint' AND object_name='network-review'"
).fetchone()[0]
assert checkpoint == 1, f"expected one portal audit checkpoint, found {checkpoint}"
connection.close()
print("Caption database invariants passed: firewall/router inventory, audit checkpoint and empty new-ticket queue.")
PY
