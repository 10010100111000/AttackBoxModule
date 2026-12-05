<?php
declare(strict_types=1);

const COLLECT_DB_HOST = '127.0.0.1';
const COLLECT_DB_NAME = 'webapp';
const COLLECT_DB_USER = 'webapp_user';
const COLLECT_DB_PASS = 'Str0ngP4ssw0rdB*12@1';
const COLLECT_ADMIN_TOKEN = 'COLLECT-ADMIN-ROLE-2022-STATIC';

function collect_db(): mysqli {
    static $db = null;
    if ($db instanceof mysqli) return $db;
    mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
    $db = new mysqli(COLLECT_DB_HOST, COLLECT_DB_USER, COLLECT_DB_PASS, COLLECT_DB_NAME);
    $db->set_charset('utf8mb4');
    return $db;
}
