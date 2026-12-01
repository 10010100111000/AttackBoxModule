#!/bin/bash
set -euo pipefail

output=/out/gnupg
gnupg_home=/tmp/environment-gnupg
mkdir -p "$output" "$gnupg_home"
chmod 0700 "$gnupg_home"

gpg --batch --homedir "$gnupg_home" --pinentry-mode loopback --passphrase '' \
    --quick-generate-key 'hish_ <hish@environment.test>' rsa2048 cert 0
fingerprint="$(gpg --batch --homedir "$gnupg_home" --with-colons --list-keys 'hish@environment.test' | awk -F: '$1 == "fpr" { print $10; exit }')"
test -n "$fingerprint"

gpg --batch --homedir "$gnupg_home" --pinentry-mode loopback --passphrase '' \
    --quick-add-key "$fingerprint" rsa2048 encr 0

cp -a "$gnupg_home/." "$output/"
find "$output" -type d -exec chmod 0755 {} \;
find "$output" -type f -exec chmod 0644 {} \;

unset fingerprint
rm -rf "$gnupg_home"
echo "Generated the Hish GPG keypair for runtime credential vault initialization"
