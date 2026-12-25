<?php
declare(strict_types=1);

$serverHash = getenv('DUPLICATI_SERVER_PASSPHRASE') ?: '';
$serverSalt = getenv('DUPLICATI_SERVER_PASSPHRASE_SALT') ?: '';
if ($serverHash === '' || $serverSalt === '') {
    fwrite(STDERR, "Missing Duplicati server authentication material\n");
    exit(1);
}

$base = 'http://127.0.0.1:8200';
$cookieFile = tempnam('/tmp', 'monitorsthree-restore-cookie-');
$nonceId = bin2hex(random_bytes(4));
$sourceDir = '/source/tmp/monitorsthree-restore-' . $nonceId;
$targetDir = $sourceDir . '-target';
$backupDir = $sourceDir . '-backup';
$sourceFile = $sourceDir . '/restore-check.txt';
$restoredFile = $targetDir . '/restore-check.txt';
$marker = 'MONITORSTHREE_DUPLICATI_RESTORE_OK_' . $nonceId;
$backupId = null;

function duplicatiRequest(string $method, string $path, ?string $body = null, array $headers = []): string
{
    global $base, $cookieFile;
    $handle = curl_init($base . $path);
    curl_setopt_array($handle, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_COOKIEJAR => $cookieFile,
        CURLOPT_COOKIEFILE => $cookieFile,
        CURLOPT_FOLLOWLOCATION => true,
        CURLOPT_CONNECTTIMEOUT => 5,
        CURLOPT_TIMEOUT => 30,
        CURLOPT_CUSTOMREQUEST => $method,
        CURLOPT_HTTPHEADER => $headers,
        CURLOPT_POSTFIELDS => $body,
    ]);
    $response = curl_exec($handle);
    $status = (int) curl_getinfo($handle, CURLINFO_HTTP_CODE);
    $error = curl_error($handle);
    curl_close($handle);
    if ($response === false || $status < 200 || $status >= 400) {
        throw new RuntimeException("$method $path failed with HTTP $status: $error " . substr((string) $response, 0, 500));
    }
    return (string) $response;
}

function duplicatiCookie(string $name): string
{
    global $cookieFile;
    $lines = is_file($cookieFile) ? file($cookieFile, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) : [];
    $value = '';
    foreach ($lines ?: [] as $line) {
        if (str_starts_with($line, '#HttpOnly_')) {
            $line = substr($line, 10);
        } elseif (str_starts_with($line, '#')) {
            continue;
        }
        $parts = explode("\t", $line);
        if (count($parts) >= 7 && $parts[5] === $name) {
            $value = rawurldecode($parts[6]);
        }
    }
    if ($value === '') {
        throw new RuntimeException("Missing Duplicati cookie: $name");
    }
    return $value;
}

function duplicatiJson(string $body, string $context): array
{
    try {
        $value = json_decode($body, true, 512, JSON_THROW_ON_ERROR);
    } catch (Throwable $error) {
        throw new RuntimeException("Invalid JSON from $context: " . substr($body, 0, 500), 0, $error);
    }
    if (!is_array($value)) {
        throw new RuntimeException("Unexpected JSON response from $context");
    }
    return $value;
}

try {
    duplicatiRequest('GET', '/');
    $xsrf = duplicatiCookie('xsrf-token');
    $nonceResponse = duplicatiJson(duplicatiRequest(
        'POST',
        '/login.cgi',
        http_build_query(['get-nonce' => '1']),
        [
            'Content-Type: application/x-www-form-urlencoded',
            'X-XSRF-Token: ' . $xsrf,
            'X-Requested-With: XMLHttpRequest',
        ]
    ), 'nonce endpoint');

    $nonce = base64_decode((string) ($nonceResponse['Nonce'] ?? ''), true);
    $storedHash = base64_decode($serverHash, true);
    $salt = base64_decode($serverSalt, true);
    if ($nonce === false || $storedHash === false || strlen($storedHash) !== 32 || $salt === false || strlen($salt) !== 32) {
        throw new RuntimeException('Invalid Base64 SHA-256 authentication material');
    }
    if (!isset($nonceResponse['Salt']) || !hash_equals($serverSalt, (string) $nonceResponse['Salt'])) {
        throw new RuntimeException('Nonce response salt does not match the current server database');
    }

    $answer = base64_encode(hash('sha256', $nonce . $storedHash, true));
    duplicatiRequest('POST', '/login.cgi', http_build_query(['password' => $answer]), [
        'Content-Type: application/x-www-form-urlencoded',
        'X-XSRF-Token: ' . duplicatiCookie('xsrf-token'),
        'X-Requested-With: XMLHttpRequest',
    ]);
    if (duplicatiCookie('session-auth') === '') {
        throw new RuntimeException('Duplicati did not issue an authenticated session cookie');
    }

    $apiHeaders = [
        'Content-Type: application/json',
        'X-XSRF-Token: ' . duplicatiCookie('xsrf-token'),
        'X-Requested-With: XMLHttpRequest',
    ];
    $backups = duplicatiJson(duplicatiRequest('GET', '/api/v1/backups', null, $apiHeaders), 'backups API');
    $originalFound = false;
    foreach ($backups as $item) {
        if (($item['Backup']['Name'] ?? '') === 'Cacti 1.2.26 Backup') {
            $originalFound = true;
            break;
        }
    }
    if (!$originalFound) {
        throw new RuntimeException('Original Cacti backup profile is missing');
    }

    foreach ([$sourceDir, $targetDir, $backupDir] as $directory) {
        if (!mkdir($directory, 0755, true) && !is_dir($directory)) {
            throw new RuntimeException("Could not create $directory");
        }
    }
    if (file_put_contents($sourceFile, $marker . "\n") === false) {
        throw new RuntimeException('Could not create the temporary backup source file');
    }

    $backupData = [
        'Backup' => [
            'Name' => 'MonitorsThree Restore Smoke ' . $nonceId,
            'Description' => 'Temporary backup used by the isolated restore smoke test',
            'Tags' => [],
            'TargetURL' => 'file://' . $backupDir . '/',
            'Sources' => [$sourceFile],
            'Settings' => [
                ['Name' => '--no-encryption', 'Value' => 'true', 'Filter' => ''],
            ],
            'Filters' => [],
            'Metadata' => (object) [],
        ],
        'Schedule' => null,
        'IsUnencryptedOrPassphraseStored' => true,
    ];
    $created = duplicatiJson(duplicatiRequest(
        'POST',
        '/api/v1/backups',
        json_encode($backupData, JSON_THROW_ON_ERROR),
        $apiHeaders
    ), 'create backup API');
    $backupId = (string) ($created['ID'] ?? $created['Id'] ?? '');
    if ($backupId === '') {
        throw new RuntimeException('Create backup API returned no backup ID: ' . json_encode($created));
    }

    duplicatiRequest('POST', '/api/v1/backup/' . rawurlencode($backupId) . '/run', '', [
        'Content-Type: application/x-www-form-urlencoded',
        'X-XSRF-Token: ' . duplicatiCookie('xsrf-token'),
        'X-Requested-With: XMLHttpRequest',
    ]);

    $backupReady = false;
    $deadline = time() + 180;
    while (time() < $deadline) {
        $active = duplicatiJson(duplicatiRequest(
            'GET',
            '/api/v1/backup/' . rawurlencode($backupId) . '/isactive',
            null,
            $apiHeaders
        ), 'backup activity API');
        $archives = glob($backupDir . '/duplicati-*.dlist.zip') ?: [];
        if (($active['Active'] ?? true) === false && count($archives) > 0) {
            $backupReady = true;
            break;
        }
        sleep(1);
    }
    if (!$backupReady) {
        throw new RuntimeException('Duplicati did not finish the temporary backup within 180 seconds');
    }

    duplicatiRequest(
        'POST',
        '/api/v1/backup/' . rawurlencode($backupId) . '/restore',
        http_build_query([
            'paths' => '',
            'time' => 'now',
            'restore-path' => $targetDir,
            'overwrite' => 'true',
            'permissions' => 'false',
            'skip-metadata' => 'false',
        ]),
        [
            'Content-Type: application/x-www-form-urlencoded',
            'X-XSRF-Token: ' . duplicatiCookie('xsrf-token'),
            'X-Requested-With: XMLHttpRequest',
        ]
    );

    $restoreReady = false;
    $deadline = time() + 180;
    while (time() < $deadline) {
        clearstatcache(true, $restoredFile);
        if (is_file($restoredFile) && trim((string) file_get_contents($restoredFile)) === $marker) {
            $restoreReady = true;
            break;
        }
        sleep(1);
    }
    if (!$restoreReady) {
        throw new RuntimeException('Duplicati did not restore the temporary source file to the requested directory');
    }

    echo "PASS: Duplicati authenticated backup API, local backup execution and file restore\n";
} catch (Throwable $error) {
    fwrite(STDERR, 'FAIL: ' . $error->getMessage() . "\n");
    exit(1);
} finally {
    @unlink($sourceFile);
    @unlink($restoredFile);
    @unlink($cookieFile);
    foreach ([$sourceDir, $targetDir, $backupDir] as $directory) {
        if (is_dir($directory)) {
            $items = new RecursiveIteratorIterator(
                new RecursiveDirectoryIterator($directory, FilesystemIterator::SKIP_DOTS),
                RecursiveIteratorIterator::CHILD_FIRST
            );
            foreach ($items as $item) {
                $item->isDir() ? @rmdir($item->getPathname()) : @unlink($item->getPathname());
            }
            @rmdir($directory);
        }
    }
}
