#!/usr/bin/env bash
set -Eeuo pipefail

service postgresql start
for attempt in $(seq 1 60); do
    if pg_isready -h 127.0.0.1 -p 5432 >/dev/null 2>&1; then break; fi
    sleep 1
done
pg_isready -h 127.0.0.1 -p 5432

if ! runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='dbuser'" | grep -qx 1; then
    runuser -u postgres -- psql -v ON_ERROR_STOP=1 -c "CREATE ROLE dbuser LOGIN PASSWORD 'RangeOfMotion%777'"
else
    runuser -u postgres -- psql -v ON_ERROR_STOP=1 -c "ALTER ROLE dbuser WITH LOGIN PASSWORD 'RangeOfMotion%777'"
fi
if ! runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_database WHERE datname='broscience'" | grep -qx 1; then
    runuser -u postgres -- createdb -O postgres broscience
fi
web_flag="$(cat /opt/broscience/flags/web.txt)"
runuser -u postgres -- psql -v ON_ERROR_STOP=1 -v web_flag="$web_flag" -d broscience -f /opt/broscience/seed.sql
chown -R postgres:postgres /var/lib/postgresql

install -d -o root -g root -m 0755 /run/sshd
ssh-keygen -A
service ssh start

cat > /etc/cron.d/broscience <<'CRON'
*/2 * * * * root /root/cron.sh >/dev/null 2>&1
*/5 * * * * root /root/webappreset.sh >/dev/null 2>&1
CRON
chmod 0644 /etc/cron.d/broscience
service cron start

exec apache2-foreground
