#!/bin/bash
set -euo pipefail
data_dir=/var/lib/postgresql/15/main
if [ -f "$data_dir/footprinting.seeded" ]; then
  exit 0
fi
chown -R postgres:postgres "$data_dir"
runuser -u postgres -- /usr/lib/postgresql/15/bin/postgres --single -D "$data_dir" -c config_file=/etc/postgresql/15/main/postgresql.conf template1 < /opt/footprinting/postgres-seed-role.sql
runuser -u postgres -- /usr/lib/postgresql/15/bin/postgres --single -D "$data_dir" -c config_file=/etc/postgresql/15/main/postgresql.conf footprinting < /opt/footprinting/postgres-seed-data.sql
touch "$data_dir/footprinting.seeded"
chown postgres:postgres "$data_dir/footprinting.seeded"
