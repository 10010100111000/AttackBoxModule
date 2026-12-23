#!/usr/bin/env bash
set -Eeuo pipefail

trap 'status=$?; printf "[heal-init] failed at line %s (exit %s): %s\n" "$LINENO" "$status" "$BASH_COMMAND" >&2; exit "$status"' ERR

log() {
    printf '[heal-init] %s\n' "$*" >&2
}

DB_CONFIG=/var/www/limesurvey/application/config/config.php
DB_PASSWORD="$(php -r 'define("BASEPATH", true); $config = require $argv[1]; echo $config["components"]["db"]["password"];' "$DB_CONFIG")"
DB_USER="$(php -r 'define("BASEPATH", true); $config = require $argv[1]; echo $config["components"]["db"]["username"];' "$DB_CONFIG")"

if [[ -z "$DB_PASSWORD" || -z "$DB_USER" ]]; then
    log "LimeSurvey database credentials are missing from its active configuration"
    exit 1
fi

log "starting PostgreSQL"
service postgresql start
for attempt in $(seq 1 40); do
    if pg_isready -h 127.0.0.1 -p 5432 >/dev/null 2>&1; then
        break
    fi
    sleep 1
done
pg_isready -h 127.0.0.1 -p 5432


role_exists="$(runuser -u postgres -- psql -XAtqc "SELECT 1 FROM pg_roles WHERE rolname='$DB_USER'")"
if [[ "$role_exists" != "1" ]]; then
    log "creating LimeSurvey database role"
    runuser -u postgres -- psql -v ON_ERROR_STOP=1 <<SQL
CREATE ROLE ${DB_USER} LOGIN PASSWORD '${DB_PASSWORD}';
SQL
else
    log "updating LimeSurvey database role password"
    runuser -u postgres -- psql -v ON_ERROR_STOP=1 <<SQL
ALTER ROLE ${DB_USER} WITH PASSWORD '${DB_PASSWORD}';
SQL
fi

database_exists="$(runuser -u postgres -- psql -XAtqc "SELECT 1 FROM pg_database WHERE datname='survey'")"
if [[ "$database_exists" != "1" ]]; then
    log "creating LimeSurvey database"
    runuser -u postgres -- createdb -O "$DB_USER" survey
fi

log "checking LimeSurvey schema"
schema_ready="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT CASE WHEN to_regclass('public.lime_users') IS NULL THEN 0 ELSE 1 END")"
if [[ "$schema_ready" != "1" ]]; then
    log "installing LimeSurvey schema and administrator through its native CLI"
    install_output="$(runuser -u www-data -- php /var/www/limesurvey/application/commands/console.php install ralph 147258369 Ralph ralph@heal.ttp 1 2>&1)" || {
        printf '%s\n' "$install_output" >&2
        log "LimeSurvey native installation command failed"
        exit 1
    }
    printf '%s\n' "$install_output" >&2
    schema_ready="$(runuser -u postgres -- psql -XAt -d survey -c "SELECT CASE WHEN to_regclass('public.lime_users') IS NULL THEN 0 ELSE 1 END")"
    if [[ "$schema_ready" != "1" ]]; then
        log "LimeSurvey CLI returned without creating its expected user table"
        exit 1
    fi
else
    log "LimeSurvey schema already exists"
fi

if [[ ! -s /var/lib/ttp/heal/survey-id ]]; then
    log "importing and activating the seeded LimeSurvey survey"
    survey_output="$(runuser -u www-data -- env YII_CONSOLE_COMMANDS=/var/www/limesurvey/application/commands php /var/www/limesurvey/application/commands/console.php healseedsurvey /opt/heal/sample-survey.lss 2>&1)" || {
        printf '%s\n' "$survey_output" >&2
        log "LimeSurvey survey import command failed"
        exit 1
    }
    printf '%s\n' "$survey_output" >&2
    survey_id="$(printf '%s\n' "$survey_output" | tail -n 1 | tr -d '\r')"
    case "$survey_id" in
        ''|*[!0-9]*) log "LimeSurvey CLI import returned an invalid survey ID"; exit 1 ;;
    esac
    printf '%s\n' "$survey_id" > /var/lib/ttp/heal/survey-id
fi

log "preparing the original Rails development database and deterministic account seed"
runuser -u ralph -- bash -lc 'cd /home/ralph/resume_api && RAILS_ENV=development bundle exec ./bin/rails db:prepare'
log "creating the original empty Rails test database with the same migrations"
runuser -u ralph -- bash -lc 'cd /home/ralph/resume_api && RAILS_ENV=test bundle exec ./bin/rails db:migrate'
ssh-keygen -A
log "starting supervised services"
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
