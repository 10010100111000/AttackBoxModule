#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

docker exec "$container" sh -ec '
  curl -fsS -H "Host: api-prod.horizontall.test" http://127.0.0.1/reviews |
    python3 -c "import json,sys; rows=json.load(sys.stdin); names={r.get(chr(110)+chr(97)+chr(109)+chr(101)) for r in rows}; assert len(rows) >= 3 and {chr(119)+chr(97)+chr(105)+chr(108), chr(100)+chr(111)+chr(101), chr(106)+chr(111)+chr(104)+chr(110)}.issubset(names), (len(rows), names)"
'
echo "PASS: Horizontall Strapi API exposes all three seeded review records from its database."
