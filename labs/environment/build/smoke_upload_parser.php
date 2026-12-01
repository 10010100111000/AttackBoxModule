<?php

declare(strict_types=1);

use Illuminate\Contracts\Console\Kernel as ConsoleKernel;
use Symfony\Component\HttpFoundation\File\UploadedFile;
use UniSharp\LaravelFilemanager\LfmPath;

require '/var/www/app/vendor/autoload.php';

$app = require '/var/www/app/bootstrap/app.php';
$app->make(ConsoleKernel::class)->bootstrap();

$png = base64_decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/s5sAAAAASUVORK5CYII=',
    true
);
if ($png === false) {
    throw new RuntimeException('Unable to decode PNG fixture');
}

$temp = tempnam(sys_get_temp_dir(), 'environment-upload-');
if ($temp === false || file_put_contents($temp, $png) === false) {
    throw new RuntimeException('Unable to create upload fixture');
}

try {
    $file = new UploadedFile($temp, 'shell.php.', 'image/png', UPLOAD_ERR_OK, true);

    if ($file->getMimeType() !== 'image/png') {
        throw new RuntimeException('Symfony did not detect the fixture as image/png: ' . $file->getMimeType());
    }

    if ($file->getClientOriginalExtension() !== '') {
        throw new RuntimeException('Trailing-dot filename should produce an empty extension');
    }

    $lfmPath = $app->make(LfmPath::class);
    $method = new ReflectionMethod(LfmPath::class, 'getNewName');
    $newName = $method->invoke($lfmPath, $file);

    if ($newName !== 'shell.php') {
        throw new RuntimeException('UniSharp filename parser did not preserve the executable basename: ' . $newName);
    }

    $storedPath = $lfmPath->setName($newName)->path('absolute');
    $expectedPath = storage_path('app/public/files/shell.php');

    if ($storedPath !== $expectedPath) {
        throw new RuntimeException('Unexpected UniSharp storage path: ' . $storedPath);
    }

    echo "PASS: real UniSharp v2.8.1 parser maps shell.php. to shell.php in public/files with server-detected PNG MIME\n";
} finally {
    @unlink($temp);
}
