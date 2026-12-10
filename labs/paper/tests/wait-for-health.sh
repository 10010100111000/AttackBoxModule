#!/usr/bin/env bash
set -euo pipefail

CONTAINER_NAME="${CONTAINER_NAME:-paper-smoke}"
for attempt in $(seq 1 660); do
  state="$(docker inspect --format '{{.State.Health.Status}}' "$CONTAINER_NAME" 2>/dev/null || true)"
  container_state="$(docker inspect --format '{{.State.Status}}' "$CONTAINER_NAME" 2>/dev/null || true)"
  if [ "$state" = "healthy" ]; then
    exit 0
  fi
  if [ "$state" = "unhealthy" ] || [ "$container_state" != "running" ]; then
    docker inspect --format '{{json .State.Health}}' "$CONTAINER_NAME" || true
    docker logs "$CONTAINER_NAME" || true
    exit 1
  fi
  if (( attempt % 60 == 0 )); then
    echo "[health] attempt=$attempt state=$state container=$CONTAINER_NAME"
    docker inspect --format '{{json .State.Health}}' "$CONTAINER_NAME" || true
    docker logs --tail 60 "$CONTAINER_NAME" || true
  fi
  sleep 1
done

docker inspect --format '{{json .State.Health}}' "$CONTAINER_NAME" || true
docker logs "$CONTAINER_NAME"
exit 1
