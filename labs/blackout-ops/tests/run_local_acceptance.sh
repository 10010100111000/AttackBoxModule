#!/bin/sh
set -eu

SCRIPT_DIR="$(CDPATH= cd "$(dirname "$0")" && pwd)"
ROOT="$(CDPATH= cd "$SCRIPT_DIR/../../.." && pwd)"
cd "$ROOT"

NETWORK_NAME="blackout-ops-acceptance-$$"
TARGET_NAME="blackout-ops-target-$$"
HOST_PORT="${HOST_PORT:-1337}"

cleanup() {
  docker rm -f "$TARGET_NAME" >/dev/null 2>&1 || true
  docker network rm "$NETWORK_NAME" >/dev/null 2>&1 || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

python3 labs/blackout-ops/tests/content_contract.py

docker build -t ttp-blackout-ops:local \
  -f labs/blackout-ops/Dockerfile labs/blackout-ops

docker build -t ttp-blackout-ops-attacker:local \
  -f labs/blackout-ops/tests/Dockerfile.attacker labs/blackout-ops

docker network create "$NETWORK_NAME"

docker run -d --name "$TARGET_NAME" \
  --network "$NETWORK_NAME" \
  --network-alias blackout-ops-target \
  --memory 2g --cpus 2 --pids-limit 256 \
  -p "$HOST_PORT:1337" \
  ttp-blackout-ops:local >/dev/null

ready=0
for attempt in $(seq 1 90); do
  status="$(docker inspect -f '{{.State.Health.Status}}' "$TARGET_NAME")"
  if [ "$status" = healthy ]; then
    ready=1
    break
  fi
  if [ "$status" = unhealthy ]; then
    docker logs "$TARGET_NAME"
    exit 1
  fi
  sleep 2
done

if [ "$ready" -ne 1 ]; then
  docker logs "$TARGET_NAME"
  echo "Blackout Ops target did not become healthy" >&2
  exit 1
fi

docker run --rm --network "$NETWORK_NAME" \
  --network-alias attacker.test \
  ttp-blackout-ops-attacker:local

echo "PASS: Blackout Ops parser, admin-browser and exact Web Flag acceptance"
