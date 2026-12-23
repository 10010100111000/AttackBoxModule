#!/bin/bash
set -euo pipefail

su -s /bin/sh redis -c '/usr/bin/redis-server /etc/redis/redis.conf' &
pid=$!
ready=0
for _ in $(seq 1 40); do
  if (exec 3<>/dev/tcp/127.0.0.1/6379) 2>/dev/null; then
    ready=1
    break
  fi
  if ! kill -0 "$pid" 2>/dev/null; then
    wait "$pid" || true
    echo "Redis server exited before opening TCP/6379." >&2
    exit 1
  fi
  sleep 0.25
done
if [[ "$ready" != 1 ]]; then
  echo "Redis server did not become ready on TCP/6379." >&2
  exit 1
fi

public_value="$(cat /etc/footprinting/redis.flag)"
private_value="$(cat /etc/footprinting/redis-private.flag)"
archive_hash="$(cat /etc/footprinting/redis-archive.sha256)"

# The target image deliberately removes redis-cli. Seed Redis with native RESP
# over a local socket, authenticating as the non-network-exposed bootstrap ACL.
exec 3<>/dev/tcp/127.0.0.1/6379
printf '*3\r\n$4\r\nAUTH\r\n$9\r\nbootstrap\r\n$16\r\nbootstrap-secret\r\n' >&3
IFS= read -r response <&3
response="${response%$'\r'}"
if [[ "$response" != "+OK" ]]; then
  printf 'Redis bootstrap AUTH failed: %s\n' "$response" >&2
  exit 1
fi

redis_set() {
  local key="$1"
  local value="$2"
  printf '*3\r\n$3\r\nSET\r\n$%s\r\n%s\r\n$%s\r\n%s\r\n' \
    "${#key}" "$key" "${#value}" "$value" >&3
  IFS= read -r response <&3
  response="${response%$'\r'}"
  if [[ "$response" != "+OK" ]]; then
    printf 'Redis bootstrap SET failed for %s: %s\n' "$key" "$response" >&2
    exit 1
  fi
}

redis_hset() {
  local key="$1"
  local field="$2"
  local value="$3"
  printf '*4\r\n$4\r\nHSET\r\n$%s\r\n%s\r\n$%s\r\n%s\r\n$%s\r\n%s\r\n' \
    "${#key}" "$key" "${#field}" "$field" "${#value}" "$value" >&3
  IFS= read -r response <&3
  response="${response%$'\r'}"
  if [[ "$response" != ":1" && "$response" != ":0" ]]; then
    printf 'Redis bootstrap HSET failed for %s: %s\n' "$key" "$response" >&2
    exit 1
  fi
}

redis_set "public:audit_flag" "$public_value"
redis_set "public:archive_password_sha256" "$archive_hash"
redis_hset "public:cache_metadata" "owner" "legacy-app"
redis_set "archive:audit_flag" "$private_value"
redis_hset "archive:metadata" "owner" "finance-ops"
exec 3>&-
wait "$pid"
