<?php
declare(strict_types=1);

ini_set('session.use_strict_mode', '0');
ini_set('session.gc_maxlifetime', '14400');
ini_set('session.save_handler', 'redis');
ini_set('session.save_path', 'tcp://127.0.0.1:6379?auth=COLLECTR3D1SPASS&database=0&prefix=PHPREDIS_SESSION:');
session_name('PHPSESSID');
session_set_cookie_params([
    'lifetime' => 0,
    'path' => '/',
    'domain' => '',
    'secure' => false,
    'httponly' => true,
    'samesite' => 'Lax',
]);
if (session_status() !== PHP_SESSION_ACTIVE) session_start();

function developer_db(): mysqli {
    static $db = null;
    if ($db instanceof mysqli) return $db;
    mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
    $db = new mysqli('127.0.0.1', 'webapp_user', 'Str0ngP4ssw0rdB*12@1', 'developers');
    $db->set_charset('utf8mb4');
    return $db;
}
function dev_h(string $value): string {
    return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
