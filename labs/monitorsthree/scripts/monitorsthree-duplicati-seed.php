<?php
declare(strict_types=1);

$base = 'http://127.0.0.1:8200';
$cookieFile = tempnam('/tmp', 'monitorsthree-duplicati-');
$ch = curl_init();

if ($cookieFile === false || $ch === false) {
    fwrite(STDERR, "Duplicati seed: unable to initialize HTTP client\n");
    exit(0);
}

curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_COOKIEJAR => $cookieFile,
    CURLOPT_COOKIEFILE => $cookieFile,
    CURLOPT_FOLLOWLOCATION => true,
    CURLOPT_CONNECTTIMEOUT => 5,
    CURLOPT_TIMEOUT => 25,
    CURLOPT_USERAGENT => 'MonitorsThree first-boot provisioning'
]);

function request(string $method, string $path, ?string $body = null, array $headers = []): string
{
    global $base, $ch;

    curl_setopt($ch, CURLOPT_URL, $base . $path);
    curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    if ($body === null) {
        curl_setopt($ch, CURLOPT_POSTFIELDS, null);
    } else {
        curl_setopt($ch, CURLOPT_POSTFIELDS, $body);
    }

    $response = curl_exec($ch);
    if ($response === false) {
        throw new RuntimeException('HTTP request failed: ' . curl_error($ch));
    }

    $status = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
    if ($status < 200 || $status >= 400) {
        throw new RuntimeException('HTTP ' . $status . ' for ' . $path . ': ' . substr((string)$response, 0, 400));
    }

    return (string)$response;
}

function xsrfCookie(): string
{
    global $ch;
    $cookies = curl_getinfo($ch, CURLINFO_COOKIELIST);
    foreach ($cookies ?: [] as $cookieLine) {
        $parts = explode("\t", $cookieLine);
        if (count($parts) >= 7 && $parts[5] === 'xsrf-token') {
            return urldecode($parts[6]);
        }
    }
    return '';
}

try {
    request('GET', '/');
    $xsrf = xsrfCookie();
    if ($xsrf === '') {
        request('GET', '/login.html');
        $xsrf = xsrfCookie();
    }
    if ($xsrf === '') {
        throw new RuntimeException('Duplicati did not issue an XSRF cookie');
    }

    $nonceResponse = request(
        'POST',
        '/login.cgi',
        http_build_query(['get-nonce' => '1']),
        ['Content-Type: application/x-www-form-urlencoded', 'X-XSRF-Token: ' . $xsrf, 'X-Requested-With: XMLHttpRequest']
    );
    $nonceData = json_decode($nonceResponse, true, 512, JSON_THROW_ON_ERROR);
    if (empty($nonceData['Nonce']) || empty($nonceData['Salt'])) {
        throw new RuntimeException('Duplicati nonce response was incomplete');
    }

    $saltedPassword = hash('sha256', 'bootstrap-only' . base64_decode($nonceData['Salt'], true), true);
    $noncePassword = base64_encode(hash('sha256', base64_decode($nonceData['Nonce'], true) . $saltedPassword, true));

    request(
        'POST',
        '/login.cgi',
        http_build_query(['password' => $noncePassword]),
        ['Content-Type: application/x-www-form-urlencoded', 'X-XSRF-Token: ' . xsrfCookie(), 'X-Requested-With: XMLHttpRequest']
    );

    $xsrf = xsrfCookie();
    $headers = ['Content-Type: application/json', 'X-XSRF-Token: ' . $xsrf, 'X-Requested-With: XMLHttpRequest'];
    $backups = json_decode(request('GET', '/api/v1/backups', null, $headers), true, 512, JSON_THROW_ON_ERROR);

    $backupId = null;
    foreach ($backups as $entry) {
        if (($entry['Backup']['Name'] ?? '') === 'Cacti Backup') {
            $backupId = (string)$entry['Backup']['ID'];
            break;
        }
    }

    if ($backupId === null) {
        $payload = [
            'IsUnencryptedOrPassphraseStored' => true,
            'Schedule' => null,
            'Backup' => [
                'ID' => null,
                'Name' => 'Cacti Backup',
                'Description' => 'Cacti web application backup',
                'Tags' => [],
                'TargetURL' => 'file:///source/opt/backups/cacti',
                'Sources' => ['/source/var/www/html/cacti'],
                'Settings' => [
                    ['Filter' => '', 'Name' => 'encryption-module', 'Value' => ''],
                    ['Filter' => '', 'Name' => 'compression-module', 'Value' => 'zip'],
                    ['Filter' => '', 'Name' => 'dblock-size', 'Value' => '50mb'],
                    ['Filter' => '', 'Name' => '--no-encryption', 'Value' => 'true']
                ],
                'Filters' => [],
                'Metadata' => new stdClass()
            ]
        ];

        $created = json_decode(
            request('POST', '/api/v1/backups', json_encode($payload, JSON_THROW_ON_ERROR), $headers),
            true,
            512,
            JSON_THROW_ON_ERROR
        );
        $backupId = isset($created['ID']) ? (string)$created['ID'] : null;
        if ($backupId === null) {
            $backups = json_decode(request('GET', '/api/v1/backups', null, $headers), true, 512, JSON_THROW_ON_ERROR);
            foreach ($backups as $entry) {
                if (($entry['Backup']['Name'] ?? '') === 'Cacti Backup') {
                    $backupId = (string)$entry['Backup']['ID'];
                    break;
                }
            }
        }
    }

    if ($backupId === null || $backupId === '') {
        throw new RuntimeException('Cacti Backup profile was not created');
    }

    $archives = glob('/source/opt/backups/cacti/duplicati-*.dlist.zip') ?: [];
    if (count($archives) === 0) {
        request('POST', '/api/v1/backup/' . rawurlencode($backupId) . '/run', '', $headers);
        for ($attempt = 0; $attempt < 120; $attempt++) {
            $archives = glob('/source/opt/backups/cacti/duplicati-*.dlist.zip') ?: [];
            if (count($archives) > 0) {
                break;
            }
            sleep(1);
        }
    }

    if (count($archives) > 0) {
        echo "Duplicati Cacti backup profile ready; archive created\n";
    } else {
        echo "Duplicati Cacti backup profile ready; initial archive did not finish during bootstrap\n";
    }
} catch (Throwable $error) {
    fwrite(STDERR, 'Duplicati seed warning: ' . $error->getMessage() . "\n");
} finally {
    curl_close($ch);
    if (is_file($cookieFile)) {
        unlink($cookieFile);
    }
}
