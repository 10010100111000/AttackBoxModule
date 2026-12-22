#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/sshd
ssh-keygen -A
apache2ctl start
exec /usr/sbin/sshd -D -e
