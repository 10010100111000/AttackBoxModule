#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

flag_rows="$(docker exec "$container" runuser -u postgres -- psql -X -A -t -d secrets -c 'SELECT COUNT(*) FROM public.flag')"
test "$flag_rows" = "1" || { echo "Funnel secrets.public.flag expected 1 row, got $flag_rows" >&2; exit 1; }

christine_tables="$(docker exec "$container" runuser -u postgres -- psql -X -A -t -d christine -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public'")"
test "$christine_tables" = "0" || { echo "Funnel christine database should have no public tables, got $christine_tables" >&2; exit 1; }

role_count="$(docker exec "$container" runuser -u postgres -- psql -X -A -t -d postgres -c "SELECT COUNT(*) FROM pg_roles WHERE rolname='christine' AND rolcanlogin")"
test "$role_count" = "1" || { echo "Funnel christine login role is missing" >&2; exit 1; }
echo "PASS: Funnel Flag table and login role are initialized; the empty christine database is intentional."
