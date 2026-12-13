#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
manifest="labs/strutted/flags/releases/1.0.0.json"
expected_web_flag="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["flags"]["web"])' "$manifest")"

# Strutted deliberately creates its SQLite database on the first successful
# image upload, not during container startup. Verify that initial state and
# exercise the real normal upload route to trigger DatabaseUtil initialization.
docker exec -e EXPECTED_WEB_FLAG="$expected_web_flag" "$container" sh -ec '
  db=/var/lib/strutted/data/url_mappings.db
  test ! -e "$db"
  test -s /etc/strutted/web.flag

  printf "%s" "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jX3sAAAAASUVORK5CYII=" |
    base64 -d > /tmp/strutted-db-contract.png

  curl -fsSL -F "upload=@/tmp/strutted-db-contract.png;type=image/png" \
    http://127.0.0.1/upload.action -o /tmp/strutted-db-contract.html
  grep -q "Shareable link" /tmp/strutted-db-contract.html
  share_id="$(grep -oE "/s/[a-f0-9]{8}" /tmp/strutted-db-contract.html | head -n 1 | cut -d/ -f3)"
  test -n "$share_id"
  curl -fsS "http://127.0.0.1/s/$share_id" | grep -q "Shared image"

  actual_flag="$(sqlite3 "$db" "SELECT CONFIG_VALUE FROM APP_CONFIG WHERE CONFIG_KEY='\\''web_flag'\\''")"
  test "$actual_flag" = "$EXPECTED_WEB_FLAG"
  test "$(sqlite3 "$db" "SELECT COUNT(*) FROM APP_CONFIG WHERE CONFIG_KEY='\\''web_flag'\\''")" = "1"
  test "$(sqlite3 "$db" "SELECT COUNT(*) FROM URL_MAPPING WHERE SHORT_ID='\\''$share_id'\\''")" = "1"
  image_path="$(sqlite3 "$db" "SELECT IMAGE_PATH FROM URL_MAPPING WHERE SHORT_ID='\\''$share_id'\\''")"
  curl -fsS "http://127.0.0.1/$image_path" | cmp - /tmp/strutted-db-contract.png

  sqlite3 "$db" "DELETE FROM URL_MAPPING WHERE SHORT_ID='\\''$share_id'\\''"
  rm -f "/var/lib/tomcat9/webapps/ROOT/$image_path"
  test "$(sqlite3 "$db" "SELECT COUNT(*) FROM URL_MAPPING")" = "0"
  test "$(sqlite3 "$db" "SELECT COUNT(*) FROM APP_CONFIG WHERE CONFIG_KEY='\\''web_flag'\\''")" = "1"
  test ! -e /etc/strutted/web.flag
  rm -f /tmp/strutted-db-contract.png /tmp/strutted-db-contract.html
'
echo "PASS: Strutted first-use SQLite initialization, exact Web Flag seed and empty upload mapping after cleanup."
