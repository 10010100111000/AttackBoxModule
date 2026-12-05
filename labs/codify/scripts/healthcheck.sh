#!/usr/bin/env bash
set -euo pipefail

curl -fsS http://127.0.0.1/ >/dev/null
curl -fsS http://127.0.0.1:3000/ >/dev/null
bash -c 'echo > /dev/tcp/127.0.0.1/22'
bash -c 'echo > /dev/tcp/127.0.0.1/3306'
