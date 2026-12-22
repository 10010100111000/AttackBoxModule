#!/usr/bin/env bash
set -euo pipefail

SOURCE=/opt/linkvortex/source
WEBROOT=/var/www/dev.linkvortex.ttp
mkdir -p /opt/linkvortex "$WEBROOT"
rm -rf "$SOURCE"
git clone --depth 1 --branch v5.58.0 https://github.com/TryGhost/Ghost.git "$SOURCE"
test "$(git -C "$SOURCE" rev-parse HEAD)" = "299cdb4387763f850887275a716153e84793077d"

python3 - "$SOURCE/ghost/core/test/regression/api/admin/authentication.test.js" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
text = path.read_text()
old = "const password = 'thisissupersafe';"
new = "const password = 'OctopiFociPilfer45';"
if text.count(old) < 1:
    raise SystemExit("Ghost v5.58.0 authentication fixture changed; refusing an unverified source patch")
path.write_text(text.replace(old, new, 1))
password = new.split("'", 2)[1]
secret = Path("/opt/linkvortex/admin-password")
secret.write_text(password + "\n")
secret.chmod(0o600)
PY

cp /opt/linkvortex/config/ghost-source.production.json "$SOURCE/config.production.json"
cat > "$SOURCE/Dockerfile.ghost" <<'DOCKER'
FROM ghost:5.58.0
# Copy the config
COPY config.production.json /var/lib/ghost/config.production.json
# Prevent installing packages
RUN rm -rf /var/lib/apt/lists/* /etc/apt/sources.list* /usr/bin/apt-get /usr/bin/apt /usr/bin/dpkg /usr/sbin/dpkg /usr/bin/dpkg-deb
# Wait for the db to be ready first
COPY wait-for-it.sh /var/lib/ghost/wait-for-it.sh
COPY entry.sh /entry.sh
RUN chmod +x /var/lib/ghost/wait-for-it.sh
RUN chmod +x /entry.sh
ENTRYPOINT ["/entry.sh"]
CMD ["node", "current/index.js"]
DOCKER
cat > "$SOURCE/wait-for-it.sh" <<'WAIT'
#!/bin/sh
set -eu
host="${1%%:*}"
port="${1##*:}"
shift
until nc -z "$host" "$port"; do sleep 1; done
exec "$@"
WAIT
cat > "$SOURCE/entry.sh" <<'ENTRY'
#!/bin/sh
set -eu
/var/lib/ghost/wait-for-it.sh mysql:3306 true
exec "$@"
ENTRY
cat >> "$SOURCE/.git/info/exclude" <<'EXCLUDE'
/config.production.json
/wait-for-it.sh
/entry.sh
EXCLUDE

git -C "$SOURCE" add -- Dockerfile.ghost ghost/core/test/regression/api/admin/authentication.test.js
git -C "$SOURCE" gc
git -C "$SOURCE" update-server-info
git -C "$SOURCE" show :ghost/core/test/regression/api/admin/authentication.test.js | grep -F 'OctopiFociPilfer45'
git -C "$SOURCE" status --short | grep -F 'Dockerfile.ghost'
git -C "$SOURCE" status --short | grep -F 'authentication.test.js'
rm -rf "$WEBROOT/.git"
cp -a "$SOURCE/.git" "$WEBROOT/.git"
chown -R root:www-data "$WEBROOT/.git"
find "$WEBROOT/.git" -type d -exec chmod 0755 {} +
find "$WEBROOT/.git" -type f -exec chmod 0644 {} +
