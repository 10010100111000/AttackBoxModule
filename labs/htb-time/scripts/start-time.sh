#!/bin/bash
set -euo pipefail

install -d -m 0755 /run/sshd /run/apache2
/usr/sbin/sshd
exec apache2ctl -D FOREGROUND
