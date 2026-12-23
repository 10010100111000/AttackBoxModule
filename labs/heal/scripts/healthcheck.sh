#!/usr/bin/env bash
set -Eeuo pipefail

frontend="$(curl -fsS -H 'Host: heal.ttp' http://127.0.0.1/)"
api="$(curl -fsS -H 'Host: api.heal.ttp' http://127.0.0.1/)"
survey_headers="$(mktemp)"
survey_body="$(curl -fsS -D "$survey_headers" -H 'Host: take-survey.heal.ttp' 'http://127.0.0.1/index.php/552933?lang=en')"
[[ "$survey_body" == *"Make PDF & PNG export better?"* ]]
grep -qi 'YII_CSRF_TOKEN=' "$survey_headers"
grep -qi 'Set-Cookie: LS-' "$survey_headers"
rm -f "$survey_headers"
pgrep -x php-fpm8.1 >/dev/null

[[ "$frontend" == *"Fast Resume Builder"* ]]
[[ "$api" == *"Rails version"* ]]

database=/home/ralph/resume-builder/api/storage/development.sqlite3
test -s "$database"
rails_admin="$(sqlite3 "$database" "SELECT COUNT(*) FROM users WHERE username='ralph' AND fullname='Administrator' AND is_admin=1;")"
test "$rails_admin" = "1"

survey_id="$(cat /var/lib/ttp/heal/survey-id)"
case "$survey_id" in
    ''|*[!0-9]*) exit 1 ;;
esac
test "$survey_id" = "552933"

survey_admin="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT COUNT(*) FROM lime_users WHERE users_name='ralph'")"
survey_active="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT COUNT(*) FROM lime_surveys WHERE sid=${survey_id} AND active='Y'")"
survey_questions="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT COUNT(*) FROM lime_questions WHERE sid=${survey_id}")"
authdb_active="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT COUNT(*) FROM lime_plugins WHERE name='Authdb' AND active=1")"
test "$survey_admin" = "1"
test "$survey_active" = "1"
test "$survey_questions" = "1"
test "$authdb_active" = "1"

pgrep -x rsyslogd >/dev/null
pg_isready -h 127.0.0.1 -p 5432 >/dev/null
curl -fsS http://127.0.0.1:8500/v1/agent/self >/dev/null
