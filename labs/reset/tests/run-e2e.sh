#!/bin/bash
set -euo pipefail

LAB_DIR="$(cd "$(dirname "$0")/.." && pwd)"
NETWORK=reset-e2e
TARGET=reset-e2e-target
TARGET_IMAGE="${RESET_TARGET_IMAGE:-ttp-reset:local}"
ATTACKER_IMAGE="${RESET_ATTACKER_IMAGE:-ttp-reset-attacker:e2e}"

cleanup() {
  docker rm -f "$TARGET" >/dev/null 2>&1 || true
  docker network rm "$NETWORK" >/dev/null 2>&1 || true
}
trap cleanup EXIT

cleanup
if [ "${RESET_SKIP_BUILD:-0}" != "1" ]; then
  docker build -f "$LAB_DIR/Dockerfile" -t "$TARGET_IMAGE" "$LAB_DIR"
  docker build -f "$LAB_DIR/tests/attacker.Dockerfile" -t "$ATTACKER_IMAGE" "$LAB_DIR"
fi
docker network create --subnet 172.30.255.0/24 "$NETWORK" >/dev/null
docker run -d --name "$TARGET" --hostname reset --network "$NETWORK" \
  --ip 172.30.255.2 --add-host reset-e2e-attacker:172.30.255.3 \
  --network-alias reset "$TARGET_IMAGE" >/dev/null

for attempt in $(seq 1 60); do
  status="$(docker inspect --format '{{.State.Health.Status}}' "$TARGET" 2>/dev/null || true)"
  if [ "$status" = healthy ]; then break; fi
  if [ "$status" = unhealthy ]; then docker logs "$TARGET"; exit 1; fi
  sleep 2
done

status="$(docker inspect --format '{{.State.Health.Status}}' "$TARGET")"
if [ "$status" != healthy ]; then
  docker logs "$TARGET"
  echo "Reset target did not become healthy (status: $status)" >&2
  exit 1
fi

docker run --rm --hostname reset-e2e-attacker --ip 172.30.255.3 \
  --network "$NETWORK" -e RESET_BASE_URL=http://reset "$ATTACKER_IMAGE"
