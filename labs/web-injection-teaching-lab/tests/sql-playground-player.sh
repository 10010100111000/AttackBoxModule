#!/bin/sh
# Player-side contract for the first-visit prompt and isolated login SQLi lesson.
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"
EXPECTED_NOTE='Internal: partner launch review is scheduled for Friday at 08:30.'

cookie_for_home() {
    response_headers="$(curl --silent --show-error --dump-header - --output /dev/null "$BASE_URL/")"
    printf '%s\n' "$response_headers" | awk 'tolower($1) == "set-cookie:" { split($2, pair, "="); print pair[2]; exit }'
}

direct_code="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' "$BASE_URL/sql-playground.php")"
test "$direct_code" = '302'

skip_cookie="$(cookie_for_home)"
first_visit="$(curl --fail --silent --show-error --cookie "PHPSESSID=$skip_cookie" "$BASE_URL/")"
printf '%s' "$first_visit" | grep -Fq 'Would you like a guided SQL injection lesson?'
skip_headers="$(curl --silent --show-error --dump-header - --output /dev/null \
  --cookie "PHPSESSID=$skip_cookie" --data-urlencode 'sql_lesson_choice=skip' "$BASE_URL/")"
printf '%s\n' "$skip_headers" | grep -Fqi 'Location: /'
home_after_skip="$(curl --fail --silent --show-error --cookie "PHPSESSID=$skip_cookie" "$BASE_URL/")"
if printf '%s' "$home_after_skip" | grep -Fq 'Would you like a guided SQL injection lesson?'; then
    echo 'Skipping the lesson displayed the first-visit prompt again.' >&2
    exit 1
fi
printf '%s' "$home_after_skip" | grep -Fq 'SQL injection lab'

start_cookie="$(cookie_for_home)"
start_headers="$(curl --silent --show-error --dump-header - --output /dev/null \
  --cookie "PHPSESSID=$start_cookie" --data-urlencode 'sql_lesson_choice=start' "$BASE_URL/")"
printf '%s\n' "$start_headers" | grep -Fqi 'Location: /sql-playground.php'
lesson="$(curl --fail --silent --show-error --cookie "PHPSESSID=$start_cookie" "$BASE_URL/sql-playground.php")"
printf '%s' "$lesson" | grep -Fq 'When a login query trusts its input'
printf '%s' "$lesson" | grep -Fq 'Partner sign in'
printf '%s' "$lesson" | grep -Fq 'What the server sent to MySQL'

payload="' OR 1=1 -- -"
injected="$(curl --fail --silent --show-error --cookie "PHPSESSID=$start_cookie" \
  --data-urlencode "username=$payload" --data-urlencode 'password=incorrect-demo-password' \
  --data-urlencode 'login_submit=1' "$BASE_URL/sql-playground.php")"
printf '%s' "$injected" | grep -Fq 'Welcome, Riley Morgan.'
printf '%s' "$injected" | grep -Fq "$EXPECTED_NOTE"
printf '%s' "$injected" | grep -Fq 'SHA2(&#039;[submitted password masked]&#039;, 256)'

passed="$(curl --fail --silent --show-error --cookie "PHPSESSID=$start_cookie" \
  --data-urlencode "answer=$EXPECTED_NOTE" --data-urlencode 'check_answer=1' "$BASE_URL/sql-playground.php")"
printf '%s' "$passed" | grep -Fq 'The partner login returned a staff record'

failed="$(curl --fail --silent --show-error --cookie "PHPSESSID=$start_cookie" \
  --data-urlencode 'answer=wrong-note' --data-urlencode 'check_answer=1' "$BASE_URL/sql-playground.php")"
printf '%s' "$failed" | grep -Fq 'does not match the staff record'

echo 'First-visit choice, isolated login SQLi, query/result trace, and answer check passed.'
