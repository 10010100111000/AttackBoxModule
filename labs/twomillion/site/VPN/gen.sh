#!/usr/bin/env bash
set -euo pipefail

username="$1"
if [[ -z "$username" ]]; then
    exit 1
fi

install -d -o www-data -g www-data -m 0775 /var/www/html/VPN/user
output="/var/www/html/VPN/user/$username.ovpn"
key_file="$(mktemp)"
cert_file="$(mktemp)"
trap 'rm -f "$key_file" "$cert_file"' EXIT

openssl req -x509 -newkey rsa:2048 -nodes \
    -keyout "$key_file" \
    -out "$cert_file" \
    -days 1 \
    -subj "/C=GB/ST=London/O=$username/CN=$username" \
    >/dev/null 2>&1

{
    printf '%s\n' \
        'client' \
        'dev tun' \
        'proto udp' \
        'remote edge-eu-free-1.2million.trytopwn.test 1337' \
        'resolv-retry infinite' \
        'nobind' \
        'persist-key' \
        'persist-tun' \
        'remote-cert-tls server' \
        'verb 3' \
        '' \
        "# Certificate Subject: O=$username, CN=$username" \
        '<cert>'
    sed -n '/-----BEGIN CERTIFICATE-----/,/-----END CERTIFICATE-----/p' "$cert_file"
    printf '%s\n' '</cert>'
} > "$output"

chown www-data:www-data "$output"
chmod 0640 "$output"
