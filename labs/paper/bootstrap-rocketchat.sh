#!/usr/bin/env bash
set -Eeuo pipefail

BASE='http://127.0.0.1:48320'
ADMIN_USER='michael'
ADMIN_PASS='MichaelScott!2022'
BOT_USER='recyclops'
BOT_PASS='Queenofblad3s!23'
REGISTRATION_SECRET='8qozr226AhkCHZdyY'

ADMIN_ID=''
ADMIN_TOKEN=''
LOGIN=''

save_login_diagnostic() {
  printf '%s' "$LOGIN" | jq 'if .data then .data |= del(.authToken) else . end' \
    > /var/log/rocketchat-login-last.json 2>/dev/null \
    || printf '%s\n' "$LOGIN" > /var/log/rocketchat-login-last.json
}

for attempt in $(seq 1 30); do
  LOGIN=$(curl --connect-timeout 5 --max-time 15 -sS -X POST -H 'Content-Type: application/json' \
    --data "{\"user\":\"$ADMIN_USER\",\"password\":\"$ADMIN_PASS\"}" \
    "$BASE/api/v1/login" 2>/dev/null || true)
  ADMIN_ID=$(printf '%s' "$LOGIN" | jq -r '.data.userId // empty' 2>/dev/null || true)
  ADMIN_TOKEN=$(printf '%s' "$LOGIN" | jq -r '.data.authToken // empty' 2>/dev/null || true)
  if [ -n "$ADMIN_ID" ] && [ -n "$ADMIN_TOKEN" ]; then
    break
  fi
  sleep 2
done

if [ -z "$ADMIN_ID" ] || [ -z "$ADMIN_TOKEN" ]; then
  save_login_diagnostic
  curl --connect-timeout 5 --max-time 15 -sS -X POST -H 'Content-Type: application/json' \
    --data "{\"organizationType\":\"community\",\"organizationName\":\"Blunder Tiffin\",\"country\":\"US\",\"language\":\"en\",\"adminUsername\":\"$ADMIN_USER\",\"adminEmail\":\"michael@office.paper\",\"adminPassword\":\"$ADMIN_PASS\",\"adminName\":\"Michael Scott\"}" \
    "$BASE/api/v1/setup" >/var/log/rocketchat-setup.log 2>&1 || true
  for attempt in $(seq 1 30); do
    LOGIN=$(curl --connect-timeout 5 --max-time 15 -sS -X POST -H 'Content-Type: application/json' \
      --data "{\"user\":\"$ADMIN_USER\",\"password\":\"$ADMIN_PASS\"}" \
      "$BASE/api/v1/login" 2>/dev/null || true)
    ADMIN_ID=$(printf '%s' "$LOGIN" | jq -r '.data.userId // empty' 2>/dev/null || true)
    ADMIN_TOKEN=$(printf '%s' "$LOGIN" | jq -r '.data.authToken // empty' 2>/dev/null || true)
    if [ -n "$ADMIN_ID" ] && [ -n "$ADMIN_TOKEN" ]; then
      break
    fi
    sleep 2
  done
fi

if [ -z "$ADMIN_ID" ] || [ -z "$ADMIN_TOKEN" ]; then
  save_login_diagnostic
  echo '[paper] unable to authenticate Rocket.Chat bootstrap administrator' >&2
  tail -n 100 /var/log/rocketchat.log >&2 || true
  exit 1
fi

api() {
  local response status
  response=$(curl --connect-timeout 5 --max-time 15 -sS -w '\n__HTTP_STATUS__:%{http_code}' \
    -H "X-User-Id: $ADMIN_ID" -H "X-Auth-Token: $ADMIN_TOKEN" \
    -H 'Content-Type: application/json' "$@")
  status="${response##*__HTTP_STATUS__:}"
  response="${response%__HTTP_STATUS__:*}"
  printf '%s %s\n' "$status" "$response" >> /var/log/rocketchat-bootstrap-api.log
  if [ "$status" -lt 200 ] || [ "$status" -ge 300 ]; then
    printf '[paper] Rocket.Chat API request failed (HTTP %s): %s\n' "$status" "$response" >&2
    return 1
  fi
  printf '%s' "$response"
}

BOT_INFO=$(api "$BASE/api/v1/users.info?username=$BOT_USER" 2>/dev/null || true)
BOT_ID=$(printf '%s' "$BOT_INFO" | jq -r '.user._id // empty' 2>/dev/null || true)
if [ -z "$BOT_ID" ]; then
  CREATE_BOT=$(api -X POST "$BASE/api/v1/users.create" \
    --data "{\"email\":\"recyclops@office.paper\",\"name\":\"Recyclops\",\"password\":\"$BOT_PASS\",\"username\":\"$BOT_USER\",\"roles\":[\"bot\"]}" \
    2>/dev/null || true)
  BOT_ID=$(printf '%s' "$CREATE_BOT" | jq -r '.user._id // empty' 2>/dev/null || true)
  if [ -z "$BOT_ID" ]; then
    CREATE_BOT=$(api -X POST "$BASE/api/v1/users.create" \
      --data "{\"email\":\"recyclops@office.paper\",\"name\":\"Recyclops\",\"password\":\"$BOT_PASS\",\"username\":\"$BOT_USER\",\"roles\":[\"user\"]}")
    BOT_ID=$(printf '%s' "$CREATE_BOT" | jq -r '.user._id // empty')
  fi
fi
test -n "$BOT_ID"

CHANNEL_INFO=$(api "$BASE/api/v1/channels.info?roomName=general" 2>/dev/null || true)
CHANNEL_ID=$(printf '%s' "$CHANNEL_INFO" | jq -r '.channel._id // empty' 2>/dev/null || true)
if [ -z "$CHANNEL_ID" ]; then
  CHANNEL_CREATE=$(api -X POST "$BASE/api/v1/channels.create" \
    --data '{"name":"general"}')
  CHANNEL_ID=$(printf '%s' "$CHANNEL_CREATE" | jq -r '.channel._id // empty')
fi
test -n "$CHANNEL_ID"

# The initial admin is provisioned directly from Rocket.Chat's ADMIN_* environment
# variables and is not guaranteed to have a subscription to the default channel.
# Join it explicitly before inviting the bot or seeding channel messages.
api -X POST "$BASE/api/v1/channels.join?roomName=general" --data '{}' >/dev/null 2>&1 || true

api -X POST "$BASE/api/v1/channels.invite" \
  --data "{\"roomId\":\"$CHANNEL_ID\",\"userId\":\"$BOT_ID\"}" >/dev/null 2>&1 || true
api -X POST "$BASE/api/v1/channels.setReadOnly" \
  --data "{\"roomId\":\"$CHANNEL_ID\",\"readOnly\":true}" >/dev/null 2>&1 || true

if [ ! -f /var/lib/paper/rocketchat-seeded ]; then
  api -X POST "$BASE/api/v1/chat.postMessage" \
    --data "{\"channel\":\"$CHANNEL_ID\",\"text\":\"Welcome to the new employee chat system. Please keep day-to-day office coordination in this channel.\"}" >/dev/null
  api -X POST "$BASE/api/v1/chat.postMessage" \
    --data "{\"channel\":\"$CHANNEL_ID\",\"text\":\"Recyclops is back online. You can send it a direct message if you need help locating an item in the sales archive.\"}" >/dev/null
  api -X POST "$BASE/api/v1/chat.postMessage" \
    --data "{\"channel\":\"$CHANNEL_ID\",\"text\":\"Reminder: internal files belong in the company archive. Do not paste private material into public channels.\"}" >/dev/null
  touch /var/lib/paper/rocketchat-seeded
fi

echo '[paper] Rocket.Chat bootstrap complete'
