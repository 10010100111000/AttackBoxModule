#!/bin/bash
set -euo pipefail
set +x

GITEA=/usr/local/bin/gitea
APP_INI=/etc/gitea/app.ini
ADMIN_USER=administrator
ADMIN_PASSWORD='CatAdmin-2026!'
AXEL_PASSWORD='aNdZwgC4tI9gnVXv_e3Q'

mkdir -p /etc/gitea /var/lib/gitea/custom/conf /var/lib/gitea/data \
    /var/lib/gitea/log /var/lib/gitea/repositories
chown git:git /etc/gitea
chmod 0750 /etc/gitea
if [ -f /var/lib/gitea/.initialized ]; then
    exit 0
fi
rm -f /var/lib/gitea/data/gitea.db /etc/gitea/app.ini
rm -rf /var/lib/gitea/repositories/*
chown -R git:git /var/lib/gitea
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
INTERNAL_TOKEN=$(python3 -c 'import secrets; print(secrets.token_hex(32))')

cat > "$APP_INI" <<EOF
APP_NAME = Cat
RUN_USER = git
RUN_MODE = prod
WORK_PATH = /var/lib/gitea
[database]
DB_TYPE = sqlite3
PATH = /var/lib/gitea/data/gitea.db
SQLITE_TIMEOUT = 500

[repository]
ROOT = /var/lib/gitea/repositories
DEFAULT_BRANCH = main

[server]
DOMAIN = localhost
ROOT_URL = http://localhost:3000/
HTTP_ADDR = 127.0.0.1
HTTP_PORT = 3000
DISABLE_SSH = true
LFS_START_SERVER = false

[service]
DISABLE_REGISTRATION = true
REQUIRE_SIGNIN_VIEW = false
DEFAULT_ALLOW_CREATE_ORGANIZATION = false
ENABLE_NOTIFY_MAIL = false

[security]
INSTALL_LOCK = true
SECRET_KEY = $SECRET_KEY
INTERNAL_TOKEN = $INTERNAL_TOKEN
PASSWORD_HASH_ALGO = pbkdf2

[mailer]
ENABLED = false

[session]
PROVIDER = memory

[log]
MODE = console
LEVEL = Info
ROOT_PATH = /var/lib/gitea/log
EOF
chown git:git "$APP_INI"
chmod 0640 "$APP_INI"

runuser -u git -- "$GITEA" --config "$APP_INI" migrate
runuser -u git -- "$GITEA" --config "$APP_INI" admin user create \
    --username "$ADMIN_USER" --password "$ADMIN_PASSWORD" \
    --email administrator@cat.trytopwn.test --admin --must-change-password=false
runuser -u git -- "$GITEA" --config "$APP_INI" admin user create \
    --username axel --password "$AXEL_PASSWORD" \
    --email axel@cat.trytopwn.test --must-change-password=false

runuser -u git -- "$GITEA" --config "$APP_INI" web >/tmp/gitea-init.log 2>&1 &
GITEA_PID=$!
cleanup() {
    kill "$GITEA_PID" >/dev/null 2>&1 || true
    wait "$GITEA_PID" >/dev/null 2>&1 || true
}
trap cleanup EXIT

ready=0
for attempt in $(seq 1 60); do
    if curl --fail --silent http://127.0.0.1:3000/user/login >/dev/null; then
        ready=1
        break
    fi
    if ! kill -0 "$GITEA_PID" >/dev/null 2>&1; then
        cat /tmp/gitea-init.log
        exit 1
    fi
    sleep 1
done
test "$ready" = 1

curl --fail --silent --show-error \
    --user "$ADMIN_USER:$ADMIN_PASSWORD" \
    --header 'Content-Type: application/json' \
    --request POST \
    --data '{"name":"Employee-management","private":true,"auto_init":false,"default_branch":"main"}' \
    http://127.0.0.1:3000/api/v1/user/repos >/dev/null

for file in /opt/cat/gitea-seed/Employee-management/*; do
    name=$(basename "$file")
    encoded=$(base64 -w0 "$file")
    printf '{"content":"%s","message":"Seed Employee Management"}' "$encoded" | \
    curl --fail --silent --show-error \
        --user "$ADMIN_USER:$ADMIN_PASSWORD" \
        --header 'Content-Type: application/json' \
        --request POST \
        --data-binary @- \
        "http://127.0.0.1:3000/api/v1/repos/administrator/Employee-management/contents/$name" >/dev/null
done

cleanup
trap - EXIT
touch /var/lib/gitea/.initialized
chown -R git:git /var/lib/gitea
