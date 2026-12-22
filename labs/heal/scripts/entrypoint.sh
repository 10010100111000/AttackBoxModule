#!/usr/bin/env bash
set -euo pipefail


DB_PASSWORD='AdmiDi0_pA$$w0rd'

service postgresql start
for attempt in $(seq 1 40); do
    if pg_isready -h 127.0.0.1 -p 5432 >/dev/null 2>&1; then break; fi
    sleep 1
done
pg_isready -h 127.0.0.1 -p 5432

if ! runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='db_user'" | grep -q 1; then
    runuser -u postgres -- psql <<SQL
CREATE ROLE db_user LOGIN PASSWORD '${DB_PASSWORD}';
SQL
else
    runuser -u postgres -- psql <<SQL
ALTER ROLE db_user WITH PASSWORD '${DB_PASSWORD}';
SQL
fi

if ! runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_database WHERE datname='survey'" | grep -q 1; then
    runuser -u postgres -- createdb -O db_user survey
fi

if ! runuser -u postgres -- psql -d survey -tAc "SELECT to_regclass('public.lime_users')" | grep -q lime_users; then
    runuser -u www-data -- /bin/sh -c "cd /var/www/limesurvey && php application/commands/console.php install ralph 147258369 'Ralph' ralph@heal.ttp"
fi

if [ ! -s /var/lib/ttp/heal/survey-id ]; then
    survey_id="$(runuser -u www-data -- /bin/sh -c 'cd /var/www/limesurvey && php application/commands/console.php healseedsurvey /opt/heal/sample-survey.lss')"
    case "$survey_id" in
        ''|*[!0-9]*) echo "LimeSurvey CLI import returned an invalid survey ID: $survey_id" >&2; exit 1 ;;
    esac
    printf '%s\n' "$survey_id" > /var/lib/ttp/heal/survey-id
    printf '{"surveyId":%s}\n' "$survey_id" > /home/ralph/resume-builder-frontend/public/survey.json
fi

runuser -u ralph -- bash -lc 'cd /home/ralph/resume-builder && RAILS_ENV=production bundle exec rails db:prepare'
ssh-keygen -A
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
