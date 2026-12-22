#!/usr/bin/env bash
set -euo pipefail

curl -fsS --max-time 3 http://127.0.0.1/ >/dev/null
curl -fsS --max-time 3 http://127.0.0.1:3000/ >/dev/null
