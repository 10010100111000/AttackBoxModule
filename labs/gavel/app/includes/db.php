<?php
require_once __DIR__ . '/config.php';
$dsn = 'mysql:unix_socket=/run/mysqld/mysqld.sock;dbname=gavel;charset=utf8mb4';
$pdo = new PDO($dsn, 'gavel', 'gavel', [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    PDO::ATTR_EMULATE_PREPARES => true,
]);
