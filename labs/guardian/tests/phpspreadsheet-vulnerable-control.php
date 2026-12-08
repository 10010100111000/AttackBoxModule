<?php
declare(strict_types=1);

require '/build/portal/vendor/autoload.php';

use PhpOffice\PhpSpreadsheet\IOFactory;
use PhpOffice\PhpSpreadsheet\Spreadsheet;
use PhpOffice\PhpSpreadsheet\Writer\Html;
use PhpOffice\PhpSpreadsheet\Writer\Xlsx;

$payload = '<b>Guardian</b>';
$book = new Spreadsheet();
$book->getActiveSheet()->setTitle('Overview');
$book->createSheet()->setTitle($payload);
$path = tempnam(sys_get_temp_dir(), 'guardian-xlsx-vulnerable-');

if ($path === false) {
    throw new RuntimeException('Could not create XLSX fixture');
}

try {
    (new Xlsx($book))->save($path);
    $loaded = IOFactory::load($path);
    $writer = new Html($loaded);
    $writer->writeAllSheets();
    $output = $writer->generateHTMLAll();
} finally {
    @unlink($path);
}

if (!str_contains($output, '>' . $payload . '</a>')) {
    fwrite(STDERR, "PhpSpreadsheet 3.7.0 did not reproduce the raw sheet-title output\n");
    exit(1);
}

echo "PASS: PhpSpreadsheet 3.7.0 emits the XLSX sheet title as raw HTML navigation\n";
