#!/bin/bash
set -euo pipefail
exec /usr/sbin/ngircd --foreground --configfile /etc/ngircd/ngircd.conf
