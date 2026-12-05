#!/bin/sh
set -eu
case "${1:-}" in
  log_message)
    printf '%s %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "message audit event" >> /home/victor/pollution_api/logs/messages.log
    ;;
  *)
    echo "unknown log action" >&2
    exit 2
    ;;
esac
