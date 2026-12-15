#!/bin/sh
set -eu
: "${EXPECTED_WEB_FLAG:?EXPECTED_WEB_FLAG is required}"

# The exploit page must already have been created and saved by Patrick through
# the real Grav Admin editor in admin-ui.py. This script is only an independent
# player-side HTTP verifier; it must never write into the target filesystem.

body=$(curl -fsS "http://127.0.0.1/racers/race-ci-twig-ui")
printf '%s' "$body" | grep -q 'uid=33(www-data)'
if ! printf '%s' "$body" | grep -Fq "$EXPECTED_WEB_FLAG"; then
    echo "FAIL: Admin-created Twig page did not return the exact Web Flag"
    printf '%s\n' "$body" | tail -n 30
    exit 1
fi
echo "PASS: Patrick's Admin-created Twig sandbox bypass executed as www-data and returned the exact Web Flag"
