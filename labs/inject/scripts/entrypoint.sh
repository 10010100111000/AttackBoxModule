#!/bin/sh
set -eu
FLAG_PATH="/opt/inject/flags/web.txt"
test -s "$FLAG_PATH"
test -s /opt/inject/app.jar
mkdir -p /var/www/WebApp/src/main/uploads
chown frank:frank /var/www/WebApp/src/main/uploads
chmod 0755 /var/www/WebApp/src/main/uploads
chown -R frank:frank /opt/inject/flags
chmod 0700 /opt/inject/flags
chmod 0400 "$FLAG_PATH"
exec su-exec frank:frank java -Dinject.flag.path="$FLAG_PATH" -jar /opt/inject/app.jar
