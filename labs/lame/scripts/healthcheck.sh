#!/usr/bin/env bash
set -euo pipefail

pgrep -x sshd >/dev/null
pgrep -x vsftpd >/dev/null
pgrep -x distccd >/dev/null
pgrep -x smbd >/dev/null
