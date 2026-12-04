#!/usr/bin/env bash
set -Eeuo pipefail

curl -fsS --max-time 3 http://127.0.0.1/health.php | grep -qx ok
curl -fsS --max-time 3 -H 'Host: soulmate.trytopwn.test' http://127.0.0.1/ | grep -q 'Meet someone'
ss -lnt | grep -q '0.0.0.0:22'
ss -lnt | grep -q '0.0.0.0:80'
ss -lnt | grep -q '127.0.0.1:2222'
if ss -lnt | grep -q '0.0.0.0:2222'; then
    echo 'Erlang SSH must remain loopback-only' >&2
    exit 1
fi
/opt/erlang/bin/erl -noshell -eval 'io:format("~s",[erlang:system_info(system_version)]),halt().' | grep -q 'erts-15.2.5'

if [ -f /opt/crushftp/CrushFTP.jar ]; then
    response="$(curl -sS --max-time 5 -H 'Host: ftp.soulmate.trytopwn.test' http://127.0.0.1/ || true)"
    printf '%s' "$response" | grep -qi 'CrushFTP'
fi
