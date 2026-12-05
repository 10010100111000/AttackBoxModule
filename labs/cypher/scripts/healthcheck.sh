#!/usr/bin/env bash
set -euo pipefail
curl --fail --silent --show-error http://127.0.0.1/healthz >/dev/null
timeout 3 bash -c '</dev/tcp/127.0.0.1/22'
timeout 3 bash -c '</dev/tcp/127.0.0.1/7687'
