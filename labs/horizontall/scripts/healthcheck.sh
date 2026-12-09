#!/bin/sh
set -eu
curl -fsS -H 'Host: horizontall.test' http://127.0.0.1/ >/dev/null
curl -fsS -H 'Host: api-prod.horizontall.test' http://127.0.0.1/admin/init >/dev/null
