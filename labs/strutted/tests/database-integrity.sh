#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
db=/var/lib/strutted/data/url_mappings.db

config_rows="$(docker exec "$container" sqlite3 "$db" "SELECT COUNT(*) FROM APP_CONFIG WHERE CONFIG_KEY='web_flag' AND length(CONFIG_VALUE)>0")"
test "$config_rows" = "1" || { echo "Strutted APP_CONFIG.web_flag must contain exactly one non-empty value" >&2; exit 1; }

mapping_rows="$(docker exec "$container" sqlite3 "$db" "SELECT COUNT(*) FROM URL_MAPPING")"
test "$mapping_rows" = "0" || { echo "Strutted URL_MAPPING should be empty before player uploads, got $mapping_rows" >&2; exit 1; }

echo "PASS: Strutted SQLite Web checkpoint exists and the fresh image-share mapping table is empty."
