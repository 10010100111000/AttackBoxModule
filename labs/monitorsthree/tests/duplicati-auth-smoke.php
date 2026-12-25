<?php
declare(strict_types=1);

$passphrase = getenv('DUPLICATI_SERVER_PASSPHRASE');
if (!is_string($passphrase) || $passphrase === '') {
    fwrite(STDERR, "Missing DUPLICATI_SERVER_PASSPHRASE\n");
    exit(1);
}

$base = 'http://127.0.0.1:8200';
$cookieFile = tempnam('/tmp', 'monitorsthree-auth-smoke-');
$ch = curl_init();
if ($cookieFile === false || $ch === false) {
    fwrite(STDERR, "Unable to initialize Duplicati auth smoke test\n");
    exit(1);
}

curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_COOKIEJAR => $cookieFile,
    CURLOPT_COOKIEFILE => $cookieFile,
    CURLOPT_FOLLOWLOCATION => true,
    CURLOPT_CONNECTTIMEOUT => 5,
    CURLOPT_TIMEOUT => 20,
    CURLOPT_USERAGENT => 'MonitorsThree Duplicati auth smoke test'
]);

function httpRequest(string $method, string $path, ?string $body = null, array $headers = []): string
{
    global $base, $ch;

    curl_setopt($ch, CURLOPT_URL, $base . $path);
    curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    curl_setopt($ch, CURLOPT_POSTFIELDS, $body);

    $response = curl_exec($ch);
    if ($response === false) {
        throw new RuntimeException('HTTP request failed: ' . curl_error($ch));
    }

    $status = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
    if ($status < 200 || $status >= 400) {
        throw new RuntimeException('HTTP ' . $status . ' for ' . $path . ': ' . substr((string)$response, 0, 300));
    }

    return (string)$response;
}

function cookieValue(string $name): string
{
    global $ch;
    foreach (curl_getinfo($ch, CURLINFO_COOKIELIST) ?: [] as $line) {
        $parts = explode("\t", $line);
        if (count($parts) >= 7 && $parts[5] === $name) {
            return urldecode($parts[6]);
        }
    }
    return '';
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
    $nonceData = json_decode($nonceResponse, true, 512, JSON_THROW_ON_ERROR);
    if (empty($nonceData['Nonce'])) {
        throw new RuntimeException('Duplicati did not return a nonce');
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
    $backups = json_decode(
        httpRequest('GET', '/api/v1/backups', null, $apiHeaders),
        true,
        512,
        JSON_THROW_ON_ERROR
    );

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
    curl_close($ch);
    if (is_file($cookieFile)) {
        unlink($cookieFile);
    }
}
