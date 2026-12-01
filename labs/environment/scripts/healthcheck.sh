#!/bin/bash
set -euo pipefail
curl --fail --silent --show-error http://127.0.0.1/up >/dev/null
for port in 22 80 8080 9000; do
  timeout 1 bash -c ":</dev/tcp/127.0.0.1/$port"
done
