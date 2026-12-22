#!/bin/bash
set -euo pipefail
su -s /bin/sh redis -c '/usr/bin/redis-server /etc/redis/redis.conf' &
pid=$!
for _ in $(seq 1 40); do
  if (exec 3<>/dev/tcp/127.0.0.1/6379) 2>/dev/null; then break; fi
  sleep 0.25
done
public_value="$(cat /etc/footprinting/redis.flag)"
private_value="$(cat /etc/footprinting/redis-private.flag)"
archive_hash="$(cat /etc/footprinting/redis-archive.sha256)"
redis-cli -h 127.0.0.1 --user bootstrap -a bootstrap-secret --no-auth-warning SET public:audit_flag "$public_value" >/dev/null
redis-cli -h 127.0.0.1 --user bootstrap -a bootstrap-secret --no-auth-warning SET public:archive_password_sha256 "$archive_hash" >/dev/null
redis-cli -h 127.0.0.1 --user bootstrap -a bootstrap-secret --no-auth-warning HSET public:cache_metadata owner legacy-app purpose migration-audit >/dev/null
redis-cli -h 127.0.0.1 --user bootstrap -a bootstrap-secret --no-auth-warning SET archive:audit_flag "$private_value" >/dev/null
redis-cli -h 127.0.0.1 --user bootstrap -a bootstrap-secret --no-auth-warning HSET archive:metadata owner finance-ops access read-only >/dev/null
wait "$pid"
