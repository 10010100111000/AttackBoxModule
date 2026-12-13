#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

docker exec "$container" sh -ec '
  curl -fsS -H "Host: api-prod.horizontall.test" http://127.0.0.1/reviews |
    node -e '\''let body = ""; process.stdin.on("data", chunk => body += chunk); process.stdin.on("end", () => { const rows = JSON.parse(body); const names = new Set(rows.map(row => row.name)); if (rows.length < 3 || !["wail", "doe", "john"].every(name => names.has(name))) { console.error("Unexpected Strapi review fixtures", rows.length, [...names]); process.exit(1); } });'\''
'
echo "PASS: Horizontall Strapi API exposes all three seeded review records from its database."
