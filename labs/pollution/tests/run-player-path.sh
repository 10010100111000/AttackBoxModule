#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "$BASH_SOURCE")/../../.." && pwd)"
RUN_ID="$RANDOM-$$"
NETWORK="ttp-pollution-manual-$RUN_ID"
TARGET="ttp-pollution-target-$RUN_ID"
TARGET_IMAGE="ttp-pollution:manual-$RUN_ID"
PLAYER_IMAGE="ttp-pollution-player:manual-$RUN_ID"

cleanup() {
    docker rm -f "$TARGET" >/dev/null 2>&1 || true
    docker network rm "$NETWORK" >/dev/null 2>&1 || true
}
trap cleanup EXIT INT TERM

command -v docker >/dev/null
command -v python3 >/dev/null

python3 "$LAB/scripts/generate_release.py" --version 0.1.0 --check

docker build --pull -t "$TARGET_IMAGE" -f "$LAB/Dockerfile" "$LAB"
docker network create --internal "$NETWORK" >/dev/null

docker run -d --name "$TARGET" --network "$NETWORK" \
    --network-alias pollution-target \
    --network-alias collect.htb \
    --network-alias forum.collect.htb \
    --network-alias developers.collect.htb \
    --memory 1536m --cpus 1.5 --pids-limit 256 \
    --security-opt no-new-privileges \
    "$TARGET_IMAGE" >/dev/null

healthy=0
for attempt in $(seq 1 180); do
    state="$(docker inspect --format '{{.State.Health.Status}}' "$TARGET" 2>/dev/null || true)"
    if [ "$state" = healthy ]; then
        healthy=1
        break
    fi
    if [ "$state" = unhealthy ]; then
        docker logs "$TARGET"
        exit 1
    fi
    sleep 2
done
if [ "$healthy" != 1 ]; then
    docker logs "$TARGET"
    echo "Pollution target did not become healthy" >&2
    exit 1
fi

docker build -t "$PLAYER_IMAGE" -f "$LAB/tests/Dockerfile.attacker" "$LAB/tests"

WEB_FLAG="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["flags"]["web"])' "$LAB/flags/releases/0.1.0.json")"
USER_FLAG="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["flags"]["user"])' "$LAB/flags/releases/0.1.0.json")"
ROOT_FLAG="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["flags"]["root"])' "$LAB/flags/releases/0.1.0.json")"

docker run --rm --network "$NETWORK" --network-alias pollution-attacker \
    -e EXPECTED_WEB_FLAG="$WEB_FLAG" \
    -e EXPECTED_USER_FLAG="$USER_FLAG" \
    -e EXPECTED_ROOT_FLAG="$ROOT_FLAG" \
    -e DB_PASSWORD='Str0ngP4ssw0rdB*12@1' \
    -e REDIS_PASSWORD='COLLECTR3D1SPASS' \
    "$PLAYER_IMAGE"

docker exec "$TARGET" test "$(stat -c '%a' /root/root.txt)" = "600"
docker exec "$TARGET" test "$(stat -c '%a' /home/victor/user.txt)" = "640"

echo "Pollution manual player-path validation: PASS"
