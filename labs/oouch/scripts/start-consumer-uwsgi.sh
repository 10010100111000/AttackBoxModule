#!/bin/sh
set -eu

/install/bin/uwsgi --ini /etc/oouch/consumer-uwsgi.ini &
uwsgi_pid=$!
trap 'kill -TERM "$uwsgi_pid" 2>/dev/null || true' TERM INT

ready=0
for attempt in $(seq 1 100); do
    if [ -S /tmp/uwsgi.socket ]; then
        chmod 0666 /tmp/uwsgi.socket
        ready=1
        break
    fi
    if ! kill -0 "$uwsgi_pid" 2>/dev/null; then
        wait "$uwsgi_pid"
        exit 1
    fi
    sleep 0.1
done

if [ "$ready" -ne 1 ]; then
    echo "consumer uWSGI socket did not become ready" >&2
    kill -TERM "$uwsgi_pid" 2>/dev/null || true
    wait "$uwsgi_pid" || true
    exit 1
fi

wait "$uwsgi_pid"
