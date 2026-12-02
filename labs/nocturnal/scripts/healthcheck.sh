#!/bin/bash
set -euo pipefail
check() {
    local label="$1"
    shift
    if ! "$@"; then
        echo "Nocturnal health failed: $label" >&2
        exit 1
    fi
}
check "HTTP PHP" curl -fsS --max-time 4 http://127.0.0.1/health.php
check "ISPConfig login route" curl -fsS --max-time 4 -o /dev/null http://127.0.0.1:8080/login/
check "MariaDB socket" mysqladmin --protocol=socket -uroot -pNocturnalDbRoot-2026! ping --silent
listeners=$(ss -ltn)
for pattern in '127.0.0.1:8080' ':22 ' ':80 '; do
    if ! grep -q "$pattern" <<<"$listeners"; then
        echo "Nocturnal health missing listener: $pattern" >&2
        echo "$listeners" >&2
        exit 1
    fi
done
check "PHP FPM" pgrep -x php-fpm7.4
check "Nginx" pgrep -x nginx
