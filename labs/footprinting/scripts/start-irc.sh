#!/bin/bash
set -euo pipefail
exec /usr/sbin/ngircd --nodaemon --config /etc/ngircd/ngircd.conf
