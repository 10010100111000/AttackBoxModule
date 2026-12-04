#!/bin/bash
set -euo pipefail

config=/root/scripts/config.json
retention_days="$(python3.8 -c 'import json; print(json.load(open("/root/scripts/config.json"))["retention"]["daily"])')"
audit_reference="$(python3.8 -c 'import json; print(json.load(open("/root/scripts/config.json"))["audit_reference"])')"

# Keep a small audit record for the cleanup operation. The reference value is
# part of the real root-owned configuration object backed up by Backrest.
printf '%s cleanup retention=%s\n' "$audit_reference" "$retention_days" >> /var/log/backrest-cleanup.log
find /var/backups -type f -name '*.tar.gz' -mtime +"$retention_days" -delete
