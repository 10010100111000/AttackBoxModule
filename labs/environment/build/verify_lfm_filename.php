<?php

declare(strict_types=1);

use Illuminate\Contracts\Console\Kernel as ConsoleKernel;
use Symfony\Component\HttpFoundation\File\UploadedFile;
use UniSharp\LaravelFilemanager\LfmPath;

require '/var/www/app/vendor/autoload.php';

$app = require '/var/www/app/bootstrap/app.php';
$app->make(ConsoleKernel::class)->bootstrap();

if (!$app->bound('image')) {
    throw new RuntimeException('Intervention Image provider is not registered');
}

if (!class_exists(\UniSharp\LaravelFilemanager\LaravelFilemanagerServiceProvider::class)) {
    throw new RuntimeException('UniSharp Laravel Filemanager provider is unavailable');
}

$temp = tempnam(sys_get_temp_dir(), 'lfm-name-check-');
if ($temp === false || file_put_contents($temp, 'filename-parser-check') === false) {
    throw new RuntimeException('Unable to create a temporary filename fixture');
}

try {
    $upload = new UploadedFile($temp, 'profile.php.', 'application/octet-stream', UPLOAD_ERR_OK, true);

    if ($upload->getClientOriginalExtension() !== '') {
        throw new RuntimeException('Symfony did not parse the trailing-dot extension as empty');
    }

    $lfm = $app->make(LfmPath::class);
    $method = new ReflectionMethod(LfmPath::class, 'getNewName');
    $storedName = $method->invoke($lfm, $upload);

    if ($storedName !== 'profile.php') {
        throw new RuntimeException('Unexpected UniSharp stored filename: ' . $storedName);
    }

    $storedPath = $lfm->setName($storedName)->path('absolute');
    if (!str_ends_with(str_replace('\\', '/', $storedPath), '/storage/app/public/files/profile.php')) {
        throw new RuntimeException('Unexpected UniSharp public storage path: ' . $storedPath);
    }

    echo "PASS: UniSharp v2.8.1 trailing-dot filename parsing and public storage path\n";
} finally {
    @unlink($temp);
}
