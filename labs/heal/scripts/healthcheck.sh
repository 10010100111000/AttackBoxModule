#!/usr/bin/env bash
set -Eeuo pipefail

frontend="$(curl -fsS -H 'Host: heal.ttp' http://127.0.0.1/)"
api="$(curl -fsS -H 'Host: api.heal.ttp' http://127.0.0.1/)"
curl -fsS -H 'Host: take-survey.heal.ttp' http://127.0.0.1/ >/dev/null

[[ "$frontend" == *"Fast Resume Builder"* ]]
[[ "$api" == *"Rails version"* ]]

database=/home/ralph/resume-builder/storage/development.sqlite3
test -s "$database"
rails_admin="$(sqlite3 "$database" "SELECT COUNT(*) FROM users WHERE username='ralph' AND role='admin' AND is_admin=1;")"
test "$rails_admin" = "1"

survey_id="$(cat /var/lib/ttp/heal/survey-id)"
case "$survey_id" in
    ''|*[!0-9]*) exit 1 ;;
esac

survey_admin="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT COUNT(*) FROM lime_users WHERE users_name='ralph'")"
survey_active="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT COUNT(*) FROM lime_surveys WHERE sid=${survey_id} AND active='Y'")"
test "$survey_admin" = "1"
test "$survey_active" = "1"

frontend_survey_id="$(php -r '$data = json_decode(file_get_contents($argv[1]), true); echo $data["surveyId"] ?? "";' /home/ralph/resume-builder-frontend/public/survey.json)"
test "$frontend_survey_id" = "$survey_id"

pg_isready -h 127.0.0.1 -p 5432 >/dev/null
curl -fsS http://127.0.0.1:8500/v1/agent/self >/dev/null
