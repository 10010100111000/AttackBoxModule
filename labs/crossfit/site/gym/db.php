<?php
mysqli_report(MYSQLI_REPORT_OFF);
$db = new mysqli('localhost', 'crossfit', 'ClubDb-2026!', 'crossfit');
if ($db->connect_errno) {
    http_response_code(503);
    exit('Club services are temporarily unavailable.');
}
$db->set_charset('utf8mb4');
