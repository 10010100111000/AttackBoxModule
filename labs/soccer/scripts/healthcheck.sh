#!/bin/sh
set -eu
curl -fsS --max-time 3 -H 'Host: soccer.htb' http://127.0.0.1:8080/ >/dev/null
curl -fsS --max-time 3 -H 'Host: soc-player.soccer.htb' http://127.0.0.1:8080/healthz >/dev/null
curl -fsS --max-time 3 -H 'Host: soc-player.soccer.htb' http://127.0.0.1:8080/matches | grep -q 'Matches'
curl -fsS --max-time 3 -H 'Host: soc-player.soccer.htb' http://127.0.0.1:8080/api/matches | grep -q 'City FC'

status=$(curl -sS --max-time 3 -o /dev/null -w '%{http_code}' -H 'Host: soccer.htb' http://127.0.0.1:8080/player/check.html)
test "$status" = 404
