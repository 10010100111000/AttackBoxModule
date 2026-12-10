#!/bin/bash
set -euo pipefail

curl --fail --silent -H 'Host: artificial.trytopwn.test' http://127.0.0.1/health >/dev/null
for port in 22 80 9898; do
    timeout 2 bash -c ":</dev/tcp/127.0.0.1/$port"
done
