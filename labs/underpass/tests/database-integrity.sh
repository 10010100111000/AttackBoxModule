#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
db_args=(--protocol=socket --socket=/run/mysqld/mysqld.sock -uroot)

radcheck="$(docker exec "$container" mariadb "${db_args[@]}" -Nse "SELECT COUNT(*) FROM raddb.radcheck WHERE attribute='MD5-Password'")"
userinfo="$(docker exec "$container" mariadb "${db_args[@]}" -Nse 'SELECT COUNT(*) FROM raddb.userinfo')"
service="$(docker exec "$container" mariadb "${db_args[@]}" -Nse "SELECT COUNT(*) FROM raddb.radcheck WHERE username='svcMosh' AND attribute='MD5-Password'")"
test "$radcheck" = "9" || { echo "Underpass radcheck expected 9 password records, got $radcheck" >&2; exit 1; }
test "$userinfo" = "9" || { echo "Underpass userinfo expected 9 profiles, got $userinfo" >&2; exit 1; }
test "$service" = "1" || { echo "Underpass svcMosh service account is missing" >&2; exit 1; }
echo "PASS: Underpass nine RADIUS records and the svcMosh account are present."
