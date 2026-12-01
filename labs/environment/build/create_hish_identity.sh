#!/bin/bash
set -euo pipefail

output=/out
gnupg_home=/tmp/environment-gnupg
mkdir -p "$output" "$gnupg_home"
chmod 0700 "$gnupg_home"

hish_password="$(openssl rand -hex 24)"
export HISH_PASSWORD="$hish_password"
export HISH_PASSWORD_HASH_PATH="$output/hish-password.hash"

php /tmp/initialize_database.php /var/www/app/database/database.sqlite

gpg --batch --homedir "$gnupg_home" --pinentry-mode loopback --passphrase '' \
    --quick-generate-key 'hish_ <hish@environment.test>' rsa2048 cert 0
fingerprint="$(gpg --batch --homedir "$gnupg_home" --with-colons --list-keys 'hish@environment.test' | awk -F: '$1 == "fpr" { print $10; exit }')"
test -n "$fingerprint"

gpg --batch --homedir "$gnupg_home" --pinentry-mode loopback --passphrase '' \
    --quick-add-key "$fingerprint" rsa2048 encr 0

printf 'ENVIRONMENT.HTB -> %s\n' "$hish_password" \
    | gpg --batch --homedir "$gnupg_home" --trust-model always \
        --encrypt --recipient 'hish@environment.test' --output "$output/keyvault.gpg"

cp -a "$gnupg_home/." "$output/gnupg/"
find "$output/gnupg" -type d -exec chmod 0755 {} \;
find "$output/gnupg" -type f -exec chmod 0644 {} \;
chmod 0644 "$output/keyvault.gpg"
chmod 0644 "$output/hish-password.hash"

unset HISH_PASSWORD HISH_PASSWORD_HASH_PATH hish_password fingerprint
rm -rf "$gnupg_home"
echo "Generated an image-local Hish credential, encrypted vault and readable GPG keyring"
