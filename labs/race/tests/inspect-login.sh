#!/bin/sh
set -eu
curl -fsS http://127.0.0.1/racers/admin/login | grep -oE 'name="[^"]+"' | sort -u
