#!/bin/bash
set -euo pipefail
for attempt in $(seq 1 30); do
    if curl --silent --show-error --output /dev/null \
        --resolve cat.trytopwn.test:80:127.0.0.1 \
        'http://cat.trytopwn.test/'; then
        break
    fi
    sleep 1
done
curl --silent --show-error --output /dev/null \
    --resolve cat.trytopwn.test:80:127.0.0.1 \
    --get \
    --data-urlencode 'loginUsername=axel' \
    --data-urlencode 'loginPassword=aNdZwgC4tI9gnVXv_e3Q' \
    --data-urlencode 'loginForm=Login' \
    'http://cat.trytopwn.test/join.php'
