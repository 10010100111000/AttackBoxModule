#!/bin/bash
set -euo pipefail
NETWORK=reset-e2e
TARGET=reset-e2e-target
cleanup(){ docker rm -f "$TARGET" >/dev/null 2>&1 || true; docker network rm "$NETWORK" >/dev/null 2>&1 || true; }
trap cleanup EXIT
cleanup
docker build -t ttp-reset:local .
docker network create "$NETWORK" >/dev/null
docker run -d --name "$TARGET" --network "$NETWORK" --network-alias reset ttp-reset:local >/dev/null
for n in $(seq 1 60); do
 status="$(docker inspect --format '{{.State.Health.Status}}' "$TARGET" 2>/dev/null || true)"
 [ "$status" = healthy ] && break
 [ "$status" = unhealthy ] && { docker logs "$TARGET"; exit 1; }
 sleep 2
done
[ "$(docker inspect --format '{{.State.Health.Status}}' "$TARGET")" = healthy ] || { docker logs "$TARGET"; exit 1; }
