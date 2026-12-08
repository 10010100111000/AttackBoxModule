<?php
$db = new mysqli('localhost', 'crossfit', 'ClubDb-2026!', 'crossfit');
if ($db->connect_errno) {
    error_log('newsletter database connection failed');
    exit(1);
}
$db->set_charset('utf8mb4');
