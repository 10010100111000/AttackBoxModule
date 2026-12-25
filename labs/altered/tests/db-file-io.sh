#!/usr/bin/env bash
set -euo pipefail

CONTAINER="${CONTAINER:?Set CONTAINER to the running Altered Docker container name or ID}"
BASE_URL="${BASE_URL:-http://127.0.0.1:8080}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEST_FILE="/srv/altered/public/__altered_file_io_test.php"
EXPECTED_FLAG="$(tr -d '\r\n' < "$SCRIPT_DIR/../flags/web.txt")"

cleanup() {
    docker exec "$CONTAINER" rm -f "$TEST_FILE" >/dev/null 2>&1 || true
}
trap cleanup EXIT

FLAG="$(docker exec "$CONTAINER" mysql \
    --protocol=socket \
    --socket=/run/mysqld/mysqld.sock \
    --user=uhc \
    --password=uhc-app-password \
    --database=uhc \
    --batch --skip-column-names \
    -e "SELECT LOAD_FILE('/var/lib/altered/web.txt');")"

[[ "$FLAG" == "$EXPECTED_FLAG" ]] || {
    printf '[FAIL] LOAD_FILE returned an unexpected value\n' >&2
    exit 1
}
printf '[PASS] MySQL LOAD_FILE reads the Web Flag\n'

docker exec "$CONTAINER" rm -f "$TEST_FILE"
SQL="SELECT '<?php echo \"altered-file-io-ok\"; ?>' INTO OUTFILE '$TEST_FILE';"
docker exec "$CONTAINER" mysql \
    --protocol=socket \
    --socket=/run/mysqld/mysqld.sock \
    --user=uhc \
    --password=uhc-app-password \
    --database=uhc \
    -e "$SQL"

BODY="$(curl -fsS "$BASE_URL/__altered_file_io_test.php")"
[[ "$BODY" == "altered-file-io-ok" ]] || {
    printf '[FAIL] PHP did not execute the MySQL-created file\n' >&2
    exit 1
}
printf '[PASS] MySQL INTO OUTFILE creates a PHP file readable by PHP-FPM\n'
