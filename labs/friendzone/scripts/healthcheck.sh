#!/bin/sh
set -eu

curl -fsS http://127.0.0.1/ >/dev/null
curl -kfsS https://127.0.0.1/ >/dev/null
dig +short @127.0.0.1 friendzone.red A | grep -qx "127.0.0.1"
pgrep -f '[s]mbd' >/dev/null
pgrep -f '[s]shd' >/dev/null
pgrep -f '[c]rond' >/dev/null
