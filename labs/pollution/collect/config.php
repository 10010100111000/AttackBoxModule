<?php
declare(strict_types=1);

const COLLECT_DB_HOST = '127.0.0.1';
const COLLECT_DB_NAME = 'webapp';
const COLLECT_DB_USER = 'webapp_user';
const COLLECT_DB_PASS = 'Str0ngP4ssw0rdB*12@1';
const COLLECT_ADMIN_TOKEN = 'ddac62a28254561001277727cb397baf';

function collect_db(): mysqli {
    static $db = null;
    if ($db instanceof mysqli) return $db;
    mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
    $db = new mysqli(COLLECT_DB_HOST, COLLECT_DB_USER, COLLECT_DB_PASS, COLLECT_DB_NAME);
    $db->set_charset('utf8mb4');
    return $db;
}

if (session_status() !== PHP_SESSION_ACTIVE) {
    ini_set('session.use_strict_mode', '0');
    ini_set('session.gc_maxlifetime', '14400');
    ini_set('session.save_handler', 'redis');
    ini_set('session.save_path', 'tcp://127.0.0.1:6379/?auth=COLLECTR3D1SPASS');
    session_name('PHPSESSID');
    session_set_cookie_params([
        'lifetime' => 0,
        'path' => '/',
        'domain' => '',
        'secure' => false,
        'httponly' => false,
        'samesite' => 'Lax',
    ]);
    session_start();
}
