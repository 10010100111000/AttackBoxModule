<?php
declare(strict_types=1);

$cookieFile = tempnam('/tmp', 'monitorsthree-package-cookie-');
$packageFile = tempnam('/tmp', 'monitorsthree-package-');
if ($cookieFile === false || $packageFile === false) {
    fwrite(STDERR, "FAIL: Could not allocate Cacti package smoke files\n");
    exit(1);
}

$base = 'http://127.0.0.1';
$probeName = 'monitorsthree-package-import-' . bin2hex(random_bytes(4)) . '.txt';
$probePath = '/var/www/html/cacti/resource/' . $probeName;
$marker = 'MONITORSTHREE_CACTI_PACKAGE_IMPORT_OK_' . bin2hex(random_bytes(8));

function cactiRequest(string $method, string $path, $body = null, array $headers = []): string
{
    global $base, $cookieFile;

    $handle = curl_init($base . $path);
    if ($handle === false) {
        throw new RuntimeException('Could not initialize cURL');
    }

    $options = [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_COOKIEJAR => $cookieFile,
        CURLOPT_COOKIEFILE => $cookieFile,
        CURLOPT_FOLLOWLOCATION => true,
        CURLOPT_MAXREDIRS => 5,
        CURLOPT_CONNECTTIMEOUT => 5,
        CURLOPT_TIMEOUT => 30,
        CURLOPT_CUSTOMREQUEST => $method,
        CURLOPT_HTTPHEADER => array_merge(['Host: cacti.monitorsthree.ttp'], $headers),
    ];
    if ($body !== null) {
        $options[CURLOPT_POSTFIELDS] = $body;
    }
    curl_setopt_array($handle, $options);

    $response = curl_exec($handle);
    $status = (int) curl_getinfo($handle, CURLINFO_RESPONSE_CODE);
    $error = curl_error($handle);
    curl_close($handle);

    if ($response === false || $status < 200 || $status >= 400) {
        throw new RuntimeException("$method $path failed with HTTP $status: $error " . substr((string) $response, 0, 400));
    }

    return (string) $response;
}

function cactiCsrf(string $html): string
{
    if (!preg_match("/csrfMagicToken='([^']+)'/", $html, $match)) {
        throw new RuntimeException('Cacti did not render its CSRF token');
    }
    return $match[1];
}

try {
    $loginPage = cactiRequest('GET', '/cacti/index.php');
    $csrf = cactiCsrf($loginPage);
    cactiRequest('POST', '/cacti/index.php', http_build_query([
        '__csrf_magic' => $csrf,
        'action' => 'login',
        'login_username' => 'admin',
        'login_password' => 'greencacti2001',
        'remember_me' => 'on',
    ]), ['Content-Type: application/x-www-form-urlencoded']);

    $importPage = cactiRequest('GET', '/cacti/package_import.php');
    if (stripos($importPage, 'Package Import') === false) {
        throw new RuntimeException('Cacti administrator cannot access Package Import');
    }
    $csrf = cactiCsrf($importPage);

    $key = openssl_pkey_new([
        'private_key_bits' => 2048,
        'private_key_type' => OPENSSL_KEYTYPE_RSA,
    ]);
    if ($key === false) {
        throw new RuntimeException('Could not generate a temporary package signing key');
    }
    $keyDetails = openssl_pkey_get_details($key);
    if (!is_array($keyDetails) || empty($keyDetails['key'])) {
        throw new RuntimeException('Could not export the temporary package public key');
    }

    if (!openssl_sign($marker, $fileSignature, $key, OPENSSL_ALGO_SHA256)) {
        throw new RuntimeException('Could not sign the benign package resource');
    }

    $unsignedPackage = implode("\n", [
        '<xml>',
        '  <info>',
        '    <name>MonitorsThree package import smoke</name>',
        '    <author>TryToPwn</author>',
        '    <homepage>https://trytopwn.com</homepage>',
        '    <email>lab@example.invalid</email>',
        '    <version>1.0</version>',
        '    <copyright>Automated smoke fixture</copyright>',
        '  </info>',
        '  <files>',
        '    <file>',
        '      <name>resource/' . $probeName . '</name>',
        '      <data>' . base64_encode($marker) . '</data>',
        '      <filesignature>' . base64_encode($fileSignature) . '</filesignature>',
        '    </file>',
        '  </files>',
        '  <publickey>' . base64_encode($keyDetails['key']) . '</publickey>',
        '   <signature></signature>',
        '</xml>',
        '',
    ]);

    if (!openssl_sign($unsignedPackage, $packageSignature, $key, OPENSSL_ALGO_SHA256)) {
        throw new RuntimeException('Could not sign the package manifest');
    }
    $signedPackage = str_replace(
        '   <signature></signature>',
        '   <signature>' . base64_encode($packageSignature) . '</signature>',
        $unsignedPackage
    );

    $compressedPackage = gzencode($signedPackage, 9);
    if ($compressedPackage === false || file_put_contents($packageFile, $compressedPackage) === false) {
        throw new RuntimeException('Could not write the signed package archive');
    }

    $preview = cactiRequest(
        'POST',
        '/cacti/package_import.php?action=save&package_location=0&preview_only=on&trust_signer=on',
        [
            '__csrf_magic' => $csrf,
            'save_component_import' => '1',
            'preview_only' => 'on',
            'trust_signer' => 'on',
            'data_source_profile' => '0',
            'import_file' => new CURLFile($packageFile, 'application/gzip', 'monitorsthree-smoke.xml.gz'),
        ]
    );
    if (strpos($preview, $probeName) === false) {
        throw new RuntimeException('Cacti package preview did not list the selected resource path');
    }
    if (!preg_match('/name=["\'](chk_file_[^"\']+)["\']/', $preview, $checkbox)) {
        throw new RuntimeException('Cacti package preview did not render its resource-file checkbox');
    }

    cactiRequest(
        'POST',
        '/cacti/package_import.php?action=save&package_location=0&preview_only=false&trust_signer=on',
        http_build_query([
            '__csrf_magic' => $csrf,
            'save_component_import' => '1',
            'preview_only' => 'false',
            'trust_signer' => 'on',
            'data_source_profile' => '0',
            $checkbox[1] => 'on',
        ]),
        ['Content-Type: application/x-www-form-urlencoded']
    );

    clearstatcache(true, $probePath);
    if (!is_file($probePath) || !hash_equals($marker, trim((string) file_get_contents($probePath)))) {
        throw new RuntimeException('Cacti did not write the selected benign resource file');
    }

    echo "PASS: Cacti verified a signed package and wrote its selected resource file\n";
} catch (Throwable $error) {
    fwrite(STDERR, 'FAIL: ' . $error->getMessage() . "\n");
    exit(1);
} finally {
    @unlink($probePath);
    @unlink($packageFile);
    @unlink($cookieFile);
}
