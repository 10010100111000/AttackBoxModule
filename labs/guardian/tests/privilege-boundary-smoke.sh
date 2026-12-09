#!/usr/bin/env bash
set -Eeuo pipefail

TARGET=guardian
WORKDIR="$(mktemp -d)"
RESTORE_NEEDED=0

restore_status() {
  if [ "$RESTORE_NEEDED" -eq 1 ]; then
    docker exec "$TARGET" install -o mark -g admins -m 0770 \
      /tmp/guardian-status.py.original /opt/scripts/utilities/utils/status.py || true
    docker exec "$TARGET" rm -rf /opt/scripts/utilities/utils/__pycache__ \
      /home/mark/guardian-pivot-marker /tmp/guardian-status.py.original \
      /tmp/guardian-status.py || true
  fi
  docker exec "$TARGET" /usr/sbin/apache2ctl -k stop \
    -f /home/mark/confs/guardian-marker.conf >/dev/null 2>&1 || true
  docker exec "$TARGET" rm -f /tmp/guardian-root-module-marker \
    /tmp/guardian-marker.pid /home/mark/confs/guardian-marker.so \
    /home/mark/confs/guardian-marker.conf || true
  rm -rf "$WORKDIR"
}
trap restore_status EXIT

cat > "$WORKDIR/status.py" <<'PY'
import os

def show_status():
    with open("/home/mark/guardian-pivot-marker", "w", encoding="utf-8") as marker:
        marker.write(str(os.geteuid()))
PY

docker exec "$TARGET" cp /opt/scripts/utilities/utils/status.py /tmp/guardian-status.py.original
RESTORE_NEEDED=1
docker cp "$WORKDIR/status.py" "$TARGET:/tmp/guardian-status.py"
docker exec "$TARGET" chown jamil:admins /tmp/guardian-status.py
docker exec "$TARGET" runuser -u jamil -- cp \
  /tmp/guardian-status.py /opt/scripts/utilities/utils/status.py
docker exec "$TARGET" rm -rf /opt/scripts/utilities/utils/__pycache__
docker exec "$TARGET" runuser -u jamil -- sudo -n -u mark \
  /opt/scripts/utilities/utilities.py system-status >/dev/null
docker exec "$TARGET" sh -c \
  'test "$(cat /home/mark/guardian-pivot-marker)" = "1001" && test "$(stat -c %u /home/mark/guardian-pivot-marker)" = "1001"'
echo "PASS: jamil writable Python import executes in mark context"

cat > "$WORKDIR/guardian-marker.c" <<'C'
#include <fcntl.h>
#include <unistd.h>
#include <httpd.h>
#include <http_config.h>

__attribute__((constructor))
static void guardian_marker_constructor(void) {
    int fd = open("/tmp/guardian-root-module-marker",
                  O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd >= 0) {
        const char marker[] = "loaded";
        (void) write(fd, marker, sizeof(marker) - 1);
        (void) close(fd);
    }
}

module AP_MODULE_DECLARE_DATA guardian_marker_module = {
    STANDARD20_MODULE_STUFF,
    NULL, NULL, NULL, NULL, NULL, NULL
};
C

chmod 0755 "$WORKDIR"
chmod 0644 "$WORKDIR/guardian-marker.c"
docker run --rm --network none \
  --user "$(id -u):$(id -g)" \
  -v "$WORKDIR:/out" ttp-guardian-attacker:ci \
  bash -lc 'gcc -shared -fPIC -I/usr/include/apache2 -I/usr/include/apr-1.0 -o /out/guardian-marker.so /out/guardian-marker.c'

cat > "$WORKDIR/guardian-marker.conf" <<'CONF'
ServerRoot /etc/apache2
PidFile /tmp/guardian-marker.pid
Listen 127.0.0.1:18081
ServerName localhost
IncludeOptional mods-enabled/mpm_prefork.load
LoadModule guardian_marker_module /home/mark/confs/guardian-marker.so
CONF

docker cp "$WORKDIR/guardian-marker.so" "$TARGET:/home/mark/confs/guardian-marker.so"
docker cp "$WORKDIR/guardian-marker.conf" "$TARGET:/home/mark/confs/guardian-marker.conf"
docker exec "$TARGET" chown mark:mark \
  /home/mark/confs/guardian-marker.so /home/mark/confs/guardian-marker.conf
docker exec "$TARGET" runuser -u mark -- sudo -n \
  /usr/local/bin/safeapache2ctl -f /home/mark/confs/guardian-marker.conf \
  >/dev/null 2>&1 || true
docker exec "$TARGET" sh -c \
  'test "$(cat /tmp/guardian-root-module-marker)" = "loaded" && test "$(stat -c %u /tmp/guardian-root-module-marker)" = "0"'
echo "PASS: safeapache2ctl loads a real Apache module in root context"
