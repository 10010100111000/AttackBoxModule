#!/usr/bin/env bash
set -Eeuo pipefail
ss -ltn | grep -Eq '(:|\])22[[:space:]]'
ss -lun | grep -Eq '(:|\])69[[:space:]]'
ss -lun | grep -Eq '(:|\])500[[:space:]]'
pgrep -x sshd >/dev/null
pgrep -f 'in.tftpd.*srv/tftp' >/dev/null
pgrep -f 'charon' >/dev/null
test -s /home/ike/user.txt
test -s /root/root.txt
