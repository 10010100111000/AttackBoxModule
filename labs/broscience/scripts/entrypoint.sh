#!/usr/bin/env bash
set -Eeuo pipefail
install -d -o postgres -g postgres -m 0700 /var/lib/postgresql/data
if [[ ! -s /var/lib/postgresql/data/PG_VERSION ]]; then
  su postgres -s /bin/bash -c '/usr/lib/postgresql/13/bin/initdb -D /var/lib/postgresql/data'
fi
su postgres -s /bin/bash -c '/usr/lib/postgresql/13/bin/pg_ctl -D /var/lib/postgresql/data -o "-h 127.0.0.1" -w start'
trap 'service cron stop || true; service ssh stop || true; su postgres -s /bin/bash -c "/usr/lib/postgresql/13/bin/pg_ctl -D /var/lib/postgresql/data -m fast -w stop" || true; apache2ctl -k stop || true' EXIT
if ! su postgres -s /bin/bash -c "psql -tAc \"SELECT 1 FROM pg_roles WHERE rolname='broscience'\"" | grep -qx 1; then
  su postgres -s /bin/bash -c "psql -c \"CREATE USER broscience WITH PASSWORD 'broscience-local-db'\""
fi
if ! su postgres -s /bin/bash -c "psql -tAc \"SELECT 1 FROM pg_database WHERE datname='broscience'\"" | grep -qx 1; then
  su postgres -s /bin/bash -c "createdb -O broscience broscience"
fi
su postgres -s /bin/bash -c "psql -d broscience -f /opt/broscience/seed.sql"
install -d -o root -g root -m 0755 /var/log/broscience
printf '%s\n' '* * * * * root /root/cron.sh' > /etc/cron.d/broscience
chmod 0644 /etc/cron.d/broscience
ssh-keygen -A
service ssh start
service cron start
exec apache2-foreground
