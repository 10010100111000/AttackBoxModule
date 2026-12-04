#!/usr/bin/env bash
set -Eeuo pipefail

ROOT=/opt/crushftp
MARKER="$ROOT/.ttp-provisioned"
ADMIN_PASSWORD="$CRUSHFTP_ADMIN_PASSWORD"
BEN_PASSWORD="$CRUSHFTP_BEN_PASSWORD"

if [ ! -f "$ROOT/CrushFTP.jar" ]; then
    echo "CrushFTP is not installed; skipping its provisioning" >&2
    exit 0
fi
if [ -f "$MARKER" ]; then
    exit 0
fi

for attempt in $(seq 1 90); do
    if curl -fsS --max-time 2 http://127.0.0.1:8080/ >/dev/null 2>&1; then
        break
    fi
    sleep 2
done
curl -fsS --max-time 3 http://127.0.0.1:8080/ >/dev/null

tunnel="$(find "$ROOT" -type f -name CrushTunnel.jar -print -quit)"
if [ -z "$tunnel" ]; then
    echo "CrushTunnel.jar missing from supplied CrushFTP archive" >&2
    exit 1
fi

# CrushTunnel is the vendor's documented administrative CLI. It creates real
# CrushFTP users and a real local-filesystem VFS mapping; no substitute API is used.
script="connect http://crushadmin:$ADMIN_PASSWORD@127.0.0.1:8080/;user user_add MainUsers ben password=$BEN_PASSWORD;user vfs_add MainUsers ben path=/webProd privs=(read)(write)(resume)(delete)(view)(makedir)(rename) url=file:///var/www/soulmate.htb/public name=webProd;user user_add MainUsers jenna password=JennaInitial!2026;quit;"
runuser -u crushftp -- java -jar "$tunnel" inline_script "$script"
touch "$MARKER"
chown crushftp:crushftp "$MARKER"
chmod 0600 "$MARKER"
echo "CrushFTP user and VFS provisioning completed"
