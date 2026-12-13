#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

users="$(docker exec "$container" runuser -u postgres -- psql -X -A -t -d lab -c 'SELECT COUNT(*) FROM xss_user')"
test "$users" = "0" || { echo "Django Debug XSS xss_user should start empty, got $users rows" >&2; exit 1; }

migration="$(docker exec "$container" runuser -u postgres -- psql -X -A -t -d lab -c "SELECT COUNT(*) FROM django_migrations WHERE app='xss' AND name='0001_initial'")"
test "$migration" = "1" || { echo "Django Debug XSS initial schema migration is missing" >&2; exit 1; }

echo "PASS: Django Debug XSS schema is migrated and the initial profile table is intentionally empty."
