#!/bin/bash
set -euo pipefail

cd /var/www/app

hish_password="$(php -r 'echo bin2hex(random_bytes(24));')"
hish_hash="$(HISH_PASSWORD="$hish_password" php -r 'echo password_hash(getenv("HISH_PASSWORD"), PASSWORD_BCRYPT, ["cost" => 12]);')"
test -n "$hish_hash"

usermod --password "$hish_hash" hish
HISH_PASSWORD_HASH="$hish_hash" php -r '
$pdo = new PDO("sqlite:/var/www/app/database/database.sqlite", null, null, [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
]);
$statement = $pdo->prepare("UPDATE users SET password = :password WHERE id = 1");
$statement->execute(["password" => getenv("HISH_PASSWORD_HASH")]);
if ($statement->rowCount() !== 1) {
    throw new RuntimeException("Unable to update the Hish application credential");
}
'

printf 'ENVIRONMENT.HTB -> %s\n' "$hish_password" \
    | gpg --batch --homedir /home/hish/.gnupg --trust-model always \
        --encrypt --recipient 'hish@environment.test' \
        --output /home/hish/backup/keyvault.gpg

chown hish:hish /home/hish/backup/keyvault.gpg
chmod 0644 /home/hish/backup/keyvault.gpg
rm -f /home/hish/.gnupg/random_seed
unset hish_password hish_hash

ssh-keygen -A
mkdir -p /run/sshd
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
