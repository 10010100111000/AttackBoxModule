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
$book->createSheet()->setTitle('Summary');
$path = tempnam(sys_get_temp_dir(), 'guardian-xlsx-vulnerable-');

if ($path === false) {
    throw new RuntimeException('Could not create XLSX fixture');
}

try {
    (new Xlsx($book))->save($path);

    // An attacker controls the XLSX package, not PhpSpreadsheet's trusted
    // in-memory worksheet API. Change only the workbook sheet-name attribute
    // after the valid workbook has been serialized.
    $zip = new ZipArchive();
    if ($zip->open($path) !== true) {
        throw new RuntimeException('Could not reopen XLSX package');
    }
    $workbookXml = $zip->getFromName('xl/workbook.xml');
    if ($workbookXml === false) {
        throw new RuntimeException('XLSX workbook.xml is missing');
    }
    $workbookXml = str_replace(
        'name="Summary"',
        'name="&lt;b&gt;Guardian&lt;/b&gt;"',
        $workbookXml,
        $replacementCount
    );
    if ($replacementCount !== 1 || !$zip->addFromString('xl/workbook.xml', $workbookXml)) {
        $zip->close();
        throw new RuntimeException('Could not write the attacker-controlled sheet title');
    }
    $zip->close();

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

echo "PASS: PhpSpreadsheet 3.7.0 emits the attacker-controlled XLSX sheet title as raw HTML navigation\n";
