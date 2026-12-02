#!/bin/sh
set -eu
test -s /home/shelly/user.txt
test -s /root/root.txt
page=$(wget -q -T 3 -O - http://127.0.0.1/)
case "$page" in *"Don't Bug Me!"*) : ;; *) exit 1 ;; esac
case "$page" in *'src="bug.svg"'*) : ;; *) exit 1 ;; esac
image=$(wget -q -T 3 -O - http://127.0.0.1/bug.svg)
case "$image" in *'<svg '*'</svg>'*) : ;; *) exit 1 ;; esac
output=$(wget -q -T 5 -O - http://127.0.0.1/cgi-bin/user.sh)
case "$output" in *'Just an uptime test script'*) : ;; *) exit 1 ;; esac
pidof sshd >/dev/null
