<?php
if (!isset($_GET['path'])) {
    die('<b>Error:</b> Missing \'path\' parameter.');
}

// Check for LFI attacks before the second URL decode.
$path = $_GET['path'];
$badwords = array("../", "etc/passwd", ".ssh");
foreach ($badwords as $badword) {
    if (strpos($path, $badword) !== false) {
        die('<b>Error:</b> Attack detected.');
    }
}

// Normalize path after the filter, preserving the original double-decode flaw.
$path = urldecode($path);
header('Content-Type: image/png');
echo file_get_contents('/var/www/html/images/' . $path);
