<?php
declare(strict_types=1);

require '/var/www/html/app/bootstrap.php';

$summary = lab_recover_catalog_file_operations();

echo 'Catalog file operation recovery: '
    . json_encode($summary, JSON_UNESCAPED_SLASHES)
    . PHP_EOL;
