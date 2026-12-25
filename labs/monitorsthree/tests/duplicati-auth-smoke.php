<?php
declare(strict_types=1);

$passphrase = getenv('DUPLICATI_SERVER_PASSPHRASE');
$passphraseSalt = getenv('DUPLICATI_SERVER_PASSPHRASE_SALT');
if (!is_string($passphrase) || $passphrase === '' || !is_string($passphraseSalt) || $passphraseSalt === '') {
    fwrite(STDERR, "Missing Duplicati passphrase or salt environment value\n");
    exit(1);
}

$base = 'http://127.0.0.1:8200';
$cookieFile = tempnam('/tmp', 'monitorsthree-auth-smoke-');
if ($cookieFile === false) {
    fwrite(STDERR, "Unable to create Duplicati cookie jar\n");
    exit(1);
}

function httpRequest(string $method, string $path, ?string $body = null, array $headers = []): string
{
    global $base, $cookieFile;

    $ch = curl_init();
    if ($ch === false) {
        throw new RuntimeException('Unable to initialize cURL');
    }

    curl_setopt_array($ch, [
        CURLOPT_URL => $base . $path,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_COOKIEJAR => $cookieFile,
        CURLOPT_COOKIEFILE => $cookieFile,
        CURLOPT_FOLLOWLOCATION => true,
        CURLOPT_CONNECTTIMEOUT => 5,
        CURLOPT_TIMEOUT => 20,
        CURLOPT_USERAGENT => 'MonitorsThree Duplicati auth smoke test',
        CURLOPT_HTTPHEADER => $headers
    ]);

    if ($method === 'POST') {
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, $body ?? '');
    }

    try {
        $response = curl_exec($ch);
        if ($response === false) {
            throw new RuntimeException('HTTP request failed: ' . curl_error($ch));
        }

        $status = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
        if ($status < 200 || $status >= 400) {
            throw new RuntimeException('HTTP ' . $status . ' for ' . $path . ': ' . substr((string)$response, 0, 300));
        }

        return (string)$response;
    } finally {
        // Closing the handle flushes the Netscape cookie jar before the next request.
        curl_close($ch);
    }
}

function cookieValue(string $name): string
{
    global $cookieFile;

    $lines = is_file($cookieFile)
        ? file($cookieFile, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES)
        : false;

    $value = '';
    foreach ($lines ?: [] as $line) {
        if (str_starts_with($line, '#HttpOnly_')) {
            $line = substr($line, strlen('#HttpOnly_'));
        } elseif (str_starts_with($line, '#')) {
            continue;
        }

        $parts = explode("\t", $line);
        if (count($parts) >= 7 && $parts[5] === $name) {
            $value = rawurldecode($parts[6]);
        }
    }

    return $value;
}

try {
    httpRequest('GET', '/');
    $xsrf = cookieValue('xsrf-token');
    if ($xsrf === '') {
        throw new RuntimeException('No XSRF cookie from Duplicati root redirect');
    }

    $headers = [
        'Content-Type: application/x-www-form-urlencoded',
        'X-XSRF-Token: ' . $xsrf,
        'X-Requested-With: XMLHttpRequest'
    ];

    $nonceResponse = httpRequest(
        'POST',
        '/login.cgi',
        http_build_query(['get-nonce' => '1']),
        $headers
    );
    try {
        $nonceData = json_decode(preg_replace('/^\\xEF\\xBB\\xBF/', '', $nonceResponse), true, 512, JSON_THROW_ON_ERROR);
    } catch (JsonException $error) {
        throw new RuntimeException('Duplicati nonce endpoint did not return JSON; body prefix: ' . substr($nonceResponse, 0, 200), 0, $error);
    }
    if (empty($nonceData['Nonce'])) {
        throw new RuntimeException('Duplicati did not return a nonce');
    }
    if (!isset($nonceData['Salt']) || !hash_equals($passphraseSalt, (string)$nonceData['Salt'])) {
        throw new RuntimeException('Duplicati nonce response salt does not match the rotated database salt');
    }

    $saltedPassphrase = base64_decode($passphrase, true);
    $nonce = base64_decode((string)$nonceData['Nonce'], true);
    if ($saltedPassphrase === false || $nonce === false) {
        throw new RuntimeException('Stored passphrase or nonce is not valid Base64');
    }

    // Reproduce the original 2.0.8.1 nonce response using the stored salted hash.
    $answer = base64_encode(hash('sha256', $nonce . $saltedPassphrase, true));
    $headers[1] = 'X-XSRF-Token: ' . cookieValue('xsrf-token');
    httpRequest(
        'POST',
        '/login.cgi',
        http_build_query(['password' => $answer]),
        $headers
    );

    if (cookieValue('session-auth') === '') {
        throw new RuntimeException('Duplicati did not issue a session-auth cookie');
    }

    $apiHeaders = [
        'Content-Type: application/json',
        'X-XSRF-Token: ' . cookieValue('xsrf-token'),
        'X-Requested-With: XMLHttpRequest'
    ];
    $backupResponse = httpRequest('GET', '/api/v1/backups', null, $apiHeaders);
    try {
        $backups = json_decode(preg_replace('/^\\xEF\\xBB\\xBF/', '', $backupResponse), true, 512, JSON_THROW_ON_ERROR);
    } catch (JsonException $error) {
        throw new RuntimeException('Duplicati backup list did not return JSON; body prefix: ' . substr($backupResponse, 0, 200), 0, $error);
    }

    $found = false;
    foreach ($backups as $entry) {
        if (($entry['Backup']['Name'] ?? '') === 'Cacti 1.2.26 Backup') {
            $found = true;
            break;
        }
    }
    if (!$found) {
        throw new RuntimeException('Authenticated API did not return the Cacti Backup profile');
    }

    echo "PASS: original Duplicati server-passphrase nonce authentication and backup API\n";
} catch (Throwable $error) {
    fwrite(STDERR, 'FAIL: ' . $error->getMessage() . "\n");
    exit(1);
} finally {
    if (is_file($cookieFile)) {
        unlink($cookieFile);
    }
}
