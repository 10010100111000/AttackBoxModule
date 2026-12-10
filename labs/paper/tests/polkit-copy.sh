#!/usr/bin/env bash
set -euo pipefail
sshpass -p "$PASSWORD" scp -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null labs/paper/tests/polkit-poc.sh "dwight@$TARGET_IP:/tmp/paper-polkit-poc.sh"
