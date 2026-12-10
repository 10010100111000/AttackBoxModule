#!/bin/sh
set -eu
curl -fsS -H 'Host: horizontall.test' http://127.0.0.1/ | grep -qi 'horizontall'
curl -fsS -H 'Host: api-prod.horizontall.test' http://127.0.0.1/admin/init | grep -q '3.0.0-beta.17.4'
curl -fsS http://127.0.0.1:8000/ >/dev/null
