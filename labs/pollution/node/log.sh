#!/bin/bash
set -eu

case "\${1:-}" in
  log_register)
    date="$(date '+%d-%m-%Y-%H:%M:%S')"
    echo "New registered user! $date" > "/home/victor/pollution_api/logs/register/log-$date.log"
    ;;
  log_login)
    date="$(date '+%d-%m-%Y-%H:%M:%S')"
    echo "User logged in! $date" > "/home/victor/pollution_api/logs/login/log-$date.log"
    ;;
  log_message)
    date="$(date '+%d-%m-%Y-%H:%M:%S')"
    echo "New message sent! $date" > "/home/victor/pollution_api/logs/message/log-$date.log"
    ;;
  *)
    echo "unknown log action" >&2
    exit 2
    ;;
esac
