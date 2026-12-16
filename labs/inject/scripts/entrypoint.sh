#!/bin/sh
set -eu
SEED_PATH="/opt/inject/flags/web.txt"
RUNTIME_FLAG_PATH="/run/inject/web.txt"
test -s "$SEED_PATH"
test -s /opt/inject/app.jar
mkdir -p /var/www/WebApp/src/main/uploads /run/inject
chown frank:frank /var/www/WebApp/src/main/uploads
chmod 0755 /var/www/WebApp/src/main/uploads

# Recreate a transient copy at every container start. The immutable seed stays
# root-only in the image layer; FlagVault deletes the runtime copy after loading.
chown root:root /opt/inject/flags "$SEED_PATH"
chmod 0700 /opt/inject/flags
chmod 0400 "$SEED_PATH"
chown frank:frank /run/inject
chmod 0700 /run/inject
cp "$SEED_PATH" "$RUNTIME_FLAG_PATH"
chown frank:frank "$RUNTIME_FLAG_PATH"
chmod 0400 "$RUNTIME_FLAG_PATH"
su-exec frank:frank test -r "$RUNTIME_FLAG_PATH"
if su-exec frank:frank test -r "$SEED_PATH"; then
  echo "The baked Flag seed must remain unreadable to the application account" >&2
  exit 1
fi
exec su-exec frank:frank java -Dinject.flag.path="$RUNTIME_FLAG_PATH" -jar /opt/inject/app.jar
