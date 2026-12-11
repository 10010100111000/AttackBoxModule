#!/bin/sh
set -eu

# Generate one unpredictable Flask signing key per container instance. The
# file lives on the writable /data tmpfs so all Gunicorn workers inherit the
# same value without baking a reusable secret into the public image.
if [ -z "$(printenv SECRET_KEY 2>/dev/null || true)" ]; then
    secret_file=/data/.flask-secret
    if [ ! -s "$secret_file" ]; then
        umask 077
        temporary_file=/data/.flask-secret.$$.tmp
        python -c 'import secrets; print(secrets.token_urlsafe(48))' > "$temporary_file"
        mv "$temporary_file" "$secret_file"
    fi
    SECRET_KEY="$(cat "$secret_file")"
    export SECRET_KEY
fi

exec "$@"
