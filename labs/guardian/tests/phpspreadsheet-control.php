<?php
declare(strict_types=1);
require '/build/portal/vendor/autoload.php';
use PhpOffice\PhpSpreadsheet\IOFactory;
use PhpOffice\PhpSpreadsheet\Spreadsheet;
use PhpOffice\PhpSpreadsheet\Writer\Html;
use PhpOffice\PhpSpreadsheet\Writer\Xlsx;
$payload = '<img src=x onerror=alert(1)>';
$book = new Spreadsheet();
$book->getActiveSheet()->setTitle('Grades');
$book->createSheet()->setTitle($payload);
$path = tempnam(sys_get_temp_dir(), 'guardian-xlsx-control-');
if ($path === false) throw new RuntimeException('Could not create XLSX fixture');
try {
    (new Xlsx($book))->save($path);
    $loaded = IOFactory::load($path);
    $html = new Html($loaded);
    $html->writeAllSheets();
    $output = $html->generateHTMLAll();
} finally { @unlink($path); }
$escaped = htmlspecialchars($payload, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
if (str_contains($output, $payload) || !str_contains($output, $escaped)) {
    fwrite(STDERR, "PhpSpreadsheet 3.8.0 did not escape the XLSX sheet title\n");
    exit(1);
}
echo "PASS: PhpSpreadsheet 3.8.0 escapes the multi-sheet XLSX navigation title\n";
