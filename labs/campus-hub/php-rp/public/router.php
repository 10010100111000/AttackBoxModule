<?php
declare(strict_types=1);

$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
if ($path === '/campus-hub.css') {
    return false;
}

require __DIR__ . '/index.php';
