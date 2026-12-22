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
    runuser -u postgres -- psql -v db_password="$DB_PASSWORD" -c "CREATE ROLE db_user LOGIN PASSWORD :'db_password';"
else
    runuser -u postgres -- psql -v db_password="$DB_PASSWORD" -c "ALTER ROLE db_user WITH PASSWORD :'db_password';" >/dev/null
fi

if ! runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_database WHERE datname='survey'" | grep -q 1; then
    runuser -u postgres -- createdb -O db_user survey
fi

if ! runuser -u postgres -- psql -d survey -tAc "SELECT to_regclass('public.lime_users')" | grep -q lime_users; then
    runuser -u www-data -- /bin/sh -c "cd /var/www/limesurvey && php application/commands/console.php install ralph 147258369 'Ralph' ralph@heal.ttp"
fi

if [ ! -s /var/lib/ttp/heal/survey-id ]; then
    apachectl start
    for attempt in $(seq 1 40); do
        code="$(curl -s -o /dev/null -w '%{http_code}' -H 'Host: take-survey.heal.ttp' http://127.0.0.1:8080/ || true)"
        if [ "$code" = "200" ] || [ "$code" = "302" ]; then break; fi
        sleep 1
    done
    php /usr/local/lib/heal-seed-survey.php
    apachectl stop
fi

runuser -u ralph -- bash -lc 'cd /home/ralph/resume-builder && RAILS_ENV=production bundle exec rails db:prepare'
ssh-keygen -A
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
