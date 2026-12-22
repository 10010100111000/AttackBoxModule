#!/bin/bash
set -euo pipefail
su -s /bin/sh redis -c '/usr/bin/redis-server /etc/redis/redis.conf' &
pid=$!
for _ in $(seq 1 40); do
  if (exec 3<>/dev/tcp/127.0.0.1/6379) 2>/dev/null; then break; fi
  sleep 0.25
done
value="$(cat /etc/footprinting/redis.flag)"
exec 3<>/dev/tcp/127.0.0.1/6379
printf '*3\r\n$3\r\nSET\r\n$10\r\naudit:flag\r\n$%s\r\n%s\r\n' "${#value}" "$value" >&3
IFS= read -r _ <&3
wait "$pid"
