#!/usr/bin/env bash
set -euo pipefail
curl -fsS http://127.0.0.1/healthz >/dev/null
pgrep -x mongod >/dev/null
pgrep -x nginx >/dev/null
