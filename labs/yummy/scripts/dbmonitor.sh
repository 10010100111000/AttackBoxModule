#!/usr/bin/env bash
set -u
exec >> /var/log/yummy-dbmonitor.log 2>&1
printf '[%s] dbmonitor start\n' "$(/usr/bin/date --iso-8601=seconds)"
timestamp="$(/usr/bin/date)"
status_file=/data/scripts/dbstatus.json
service=mysql
response=down

if /usr/bin/mysqladmin --protocol=tcp -h127.0.0.1 -uchef -p3wDo7gSRZIwIHRxZ! ping --silent >/dev/null 2>&1; then
  response=active
fi

latest_fixer() {
  /usr/bin/ls -1 /data/scripts/fixer-v* 2>/dev/null | /usr/bin/sort -V | /usr/bin/tail -n 1
}

printf 'mysql_ping=%s status_exists=%s\n' "$response" "$([ -f "$status_file" ] && echo yes || echo no)"
if [ "$response" != "active" ]; then
  /usr/bin/echo "{\"status\": \"The database is down\", \"time\": \"$timestamp\"}" > "$status_file"
  latest_version="$(latest_fixer)"
  if [ -n "$latest_version" ]; then
    printf 'running fixer=%s as=%s\n' "$latest_version" "$(/usr/bin/id -un)"
    /bin/bash "$latest_version"
  fi
else
  if [ -f "$status_file" ]; then
    if /usr/bin/grep -q "database is down" "$status_file" 2>/dev/null; then
      /usr/bin/rm -f "$status_file"
    else
      /usr/bin/rm -f "$status_file"
      latest_version="$(latest_fixer)"
      if [ -n "$latest_version" ]; then
        printf 'running fixer=%s as=%s\n' "$latest_version" "$(/usr/bin/id -un)"
        /bin/bash "$latest_version"
      fi
    fi
  fi
fi
