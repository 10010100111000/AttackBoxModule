#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
db_args=(--protocol=socket --socket=/run/mysqld/mysqld.sock -uroot)

players="$(docker exec "$container" mariadb "${db_args[@]}" -Nse 'SELECT COUNT(*) FROM november.players')"
flag_rows="$(docker exec "$container" mariadb "${db_args[@]}" -Nse 'SELECT COUNT(*) FROM november.flag')"
test "$players" = "5" || { echo "Union november.players expected 5 rows, got $players" >&2; exit 1; }
test "$flag_rows" = "1" || { echo "Union november.flag expected 1 row, got $flag_rows" >&2; exit 1; }
echo "PASS: Union player eligibility fixture and one-row qualifier table are initialized."
