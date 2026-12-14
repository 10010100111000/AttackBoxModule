#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

tasks="$(docker exec "$container" mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -Nse 'SELECT COUNT(*) FROM laravel.tasks')"
test "$tasks" = "0" || { echo "Health tasks should be empty on a fresh target, got $tasks" >&2; exit 1; }

susanne="$(docker exec "$container" sqlite3 /opt/gogs/data/gogs.db "SELECT COUNT(*) FROM user WHERE lower_name='susanne' AND length(description)>0")"
test "$susanne" = "1" || { echo "Health Gogs susanne profile or seeded Web checkpoint is missing" >&2; exit 1; }

echo "PASS: Health Gogs profile checkpoint is seeded; player-created Laravel monitoring tasks start empty."
