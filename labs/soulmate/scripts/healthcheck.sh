#!/usr/bin/env bash
set -Eeuo pipefail

curl -fsS --max-time 3 http://127.0.0.1/health.php | grep -qx ok
curl -fsS --max-time 3 -H 'Host: soulmate.trytopwn.test' http://127.0.0.1/ | grep -q 'Meet someone'
ss -lnt | grep -q '0.0.0.0:22'
ss -lnt | grep -q '0.0.0.0:80'
ss -lnt | grep -q '127.0.0.1:2222'
ss -lnt | grep -q '0.0.0.0:4369'
if ss -lnt | grep -Eq '0.0.0.0:2222'; then
    echo 'Erlang SSH must remain loopback-only; EPMD is internal and not Docker-published' >&2
    exit 1
fi
test "$(cat /opt/erlang/lib/erlang/releases/27/OTP_VERSION)" = "27.3.2"
test -f /opt/erlang/lib/erlang/lib/ssh-5.2.9/ebin/ssh.app
grep -Fq '{vsn, "5.2.9"}' /opt/erlang/lib/erlang/lib/ssh-5.2.9/ebin/ssh.app
/opt/erlang/bin/erl -noshell -eval 'io:format("~s",[erlang:system_info(system_version)]),halt().' | grep -q 'erts-15.2.5'

if [ -f /opt/crushftp/CrushFTP.jar ]; then
    test -f /opt/crushftp/.ttp-ready
    status="$(curl -sS -o /dev/null -w '%{http_code}' --max-time 5 -H 'Host: ftp.soulmate.trytopwn.test' http://127.0.0.1/ || true)"
    case "$status" in
        200|301|302|401|403) ;;
        *) echo "CrushFTP WebInterface unavailable (HTTP $status)" >&2; exit 1 ;;
    esac
fi
