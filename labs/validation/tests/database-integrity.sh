#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
db_args=(--protocol=socket --socket=/run/mysqld/mysqld.sock -uroot)

rows="$(docker exec "$container" mariadb "${db_args[@]}" -Nse 'SELECT COUNT(*) FROM registration.registration')"
test "$rows" = "0" || { echo "Validation registration table must start empty, got $rows rows" >&2; exit 1; }

table="$(docker exec "$container" mariadb "${db_args[@]}" -Nse "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='registration' AND table_name='registration'")"
test "$table" = "1" || { echo "Validation registration table is missing" >&2; exit 1; }

grants="$(docker exec "$container" mariadb "${db_args[@]}" -Nse "SHOW GRANTS FOR 'uhc'@'localhost'")"
printf '%s' "$grants" | grep -q 'FILE' || { echo "Validation uhc account is missing the intended MariaDB FILE privilege" >&2; exit 1; }
echo "PASS: Validation schema and FILE grant exist; player registration rows are empty on a fresh target."
