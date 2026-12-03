#!/usr/bin/env bash
set -euo pipefail
cd /var/www/html

if [[ ! -f bl-content/databases/site.php ]]; then
  : "${BLUDIT_ADMIN_PASSWORD:?BLUDIT_ADMIN_PASSWORD is required for initial installation}"
  if [[ ${#BLUDIT_ADMIN_PASSWORD} -lt 12 ]]; then
    echo "BLUDIT_ADMIN_PASSWORD must be at least 12 characters" >&2
    exit 1
  fi

  apache2-foreground &
  installer_pid=$!
  trap 'kill -TERM "$installer_pid" 2>/dev/null || true' EXIT
  ready=0
  for i in $(seq 1 45); do
    if curl -fsS -o /dev/null http://127.0.0.1/install.php; then ready=1; break; fi
    kill -0 "$installer_pid" 2>/dev/null || { echo "Apache died during installation" >&2; exit 1; }
    sleep 1
  done
  test "$ready" = 1 || { echo "Installer not ready" >&2; exit 1; }
  curl -fsS --retry 2 --max-time 25 -o /dev/null \
    --data-urlencode "password=${BLUDIT_ADMIN_PASSWORD}" \
    --data-urlencode "timezone=UTC" \
    http://127.0.0.1/install.php
  test -f bl-content/databases/site.php || { echo "Bludit installation failed" >&2; exit 1; }
  php /usr/local/share/blunder/seed-content.php
  chown -R www-data:www-data /var/www/html/bl-content
  kill -TERM "$installer_pid"
  wait "$installer_pid" || true
  trap - EXIT
  echo "Bludit upstream installation complete"
fi

exec "$@"
