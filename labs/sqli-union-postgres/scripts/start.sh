#!/bin/sh
# One unprivileged user runs PostgreSQL (loopback only), the Node app
# and the ops sshd (key-only, port 2222).
set -eu
umask 027
PGDATA="${PGDATA:-/var/lib/bookstore/pgdata}"
PGBIN="$(dirname "$(command -v postgres || ls /usr/lib/postgresql/*/bin/postgres | head -1)")"
export PATH="$PGBIN:$PATH"

for f in web.txt user.txt; do
  if [ ! -s "/opt/bookstore/private/$f" ] || ! grep -Eq '^TTP\{[a-z2-7]{16}\}$' "/opt/bookstore/private/$f"; then
    echo "bookstore: missing or invalid baked flag $f" >&2; exit 1
  fi
done

mkdir -p "$PGDATA" /run/bookstore
if [ ! -s "$PGDATA/PG_VERSION" ]; then
  initdb -D "$PGDATA" -U bookstore --auth=trust --encoding=UTF8 >/dev/null
fi
pg_ctl -D "$PGDATA" -l /run/bookstore/postgres.log \
  -o "-h 127.0.0.1 -p 5432 -k /run/bookstore" -w start
# Create the application database on first boot.
if ! psql -h 127.0.0.1 -U bookstore -d postgres -tAc \
     "SELECT 1 FROM pg_database WHERE datname='bookstore'" | grep -q 1; then
  createdb -h 127.0.0.1 -U bookstore bookstore
fi

/usr/sbin/sshd -f /opt/bookstore/ssh/sshd_config -E /run/bookstore/sshd.log
node /srv/bookstore/server.js &
app_pid=$!
trap 'kill "$app_pid" 2>/dev/null || true; pg_ctl -D "$PGDATA" -m fast stop >/dev/null 2>&1 || true' TERM INT EXIT
wait "$app_pid"
