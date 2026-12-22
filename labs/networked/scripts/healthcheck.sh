#!/bin/bash
set -e
curl --fail --silent --show-error http://127.0.0.1/ >/dev/null
pgrep -x httpd >/dev/null
pgrep -x sshd >/dev/null
pgrep -x crond >/dev/null
test -x /sbin/ifup
