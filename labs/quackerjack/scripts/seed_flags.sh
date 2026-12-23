#!/bin/bash
set -euo pipefail

MANIFEST="/opt/quackerjack/flags/manifest.json"

get_flag() {
    python -c 'import json,sys; data=json.load(open(sys.argv[1])); print([item["value"] for item in data["flags"] if item["id"] == sys.argv[2]][0])' "$MANIFEST" "$1"
}

WEB_FLAG="$(get_flag web)"
USER_FLAG="$(get_flag user)"
ROOT_FLAG="$(get_flag root)"

sed "s|__WEB_FLAG__|$WEB_FLAG|g" /opt/quackerjack/seed.sql | mysql -uroot rconfig

printf '%s\n' "$USER_FLAG" > /home/rconfig/local.txt
printf '%s\n' "$ROOT_FLAG" > /root/proof.txt

chown root:root /home/rconfig/local.txt /root/proof.txt
chmod 0644 /home/rconfig/local.txt
chmod 0600 /root/proof.txt
