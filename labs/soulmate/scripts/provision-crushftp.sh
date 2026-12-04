#!/usr/bin/env bash
set -Eeuo pipefail

ROOT=/opt/crushftp
MARKER="$ROOT/.ttp-ready"

if [ ! -f "$ROOT/CrushFTP.jar" ]; then
    echo "CrushFTP is not installed; core-only mode does not provision or simulate it"
    exit 0
fi

# The first-run administrative account is created with CrushFTP's own -a
# switch in the container entrypoint. The learner uses the real User Manager
# to create the exploit-created account's VFS mappings.
for attempt in $(seq 1 180); do
    status="$(curl -sS -o /dev/null -w '%{http_code}' --max-time 2 http://127.0.0.1:8080/WebInterface/ 2>/dev/null || true)"
    case "$status" in
        200|301|302|401|403)
            touch "$MARKER"
            chown crushftp:crushftp "$MARKER"
            chmod 0600 "$MARKER"
            echo "CrushFTP WebInterface is ready; no users or VFS entries were pre-created"
            exit 0
            ;;
    esac
    sleep 2
done

echo "CrushFTP WebInterface did not become ready" >&2
exit 1
