#!/bin/sh
set -eu
case "${1:-}" in
  log_register)
    date -u '+%d-%m-%Y-%H:%M:%S' > /home/victor/pollution_api/logs/register/last-registration.txt
    ;;
  log_login)
    date -u '+%d-%m-%Y-%H:%M:%S' > /home/victor/pollution_api/logs/login/last-login.txt
    ;;
  log_message)
    date -u '+%d-%m-%Y-%H:%M:%S' > /home/victor/pollution_api/logs/message/last-message.txt
    ;;
  *)
    echo "unknown log action" >&2
    exit 2
    ;;
esac
