<?php
declare(strict_types=1);

function lab_db(): PDO
{
    static $connection = null;
    if ($connection instanceof PDO) {
        return $connection;
    }

    $host = getenv('LAB_DB_HOST') ?: '127.0.0.1';
    $port = (int) (getenv('LAB_DB_PORT') ?: 3306);
    $database = getenv('LAB_DB_NAME') ?: 'northstar';
    $username = getenv('LAB_DB_USER') ?: 'northstar_app';
    $password = getenv('LAB_DB_PASSWORD') ?: 'northstar-lab-74';

    $dsn = sprintf('mysql:host=%s;port=%d;dbname=%s;charset=utf8mb4', $host, $port, $database);
    $connection = new PDO($dsn, $username, $password, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
        PDO::MYSQL_ATTR_MULTI_STATEMENTS => false,
    ]);

    return $connection;
}
