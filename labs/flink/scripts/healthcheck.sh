#!/usr/bin/env bash
set -euo pipefail
curl -fsS --max-time 5 http://127.0.0.1:8081/overview | grep -q '"flink-version":"2.0.0"'
pgrep -u david -f 'StandaloneSessionClusterEntrypoint' >/dev/null
pgrep -u david -f 'TaskManagerRunner' >/dev/null
pgrep -x sshd >/dev/null
