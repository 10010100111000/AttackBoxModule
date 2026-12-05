<?php
declare(strict_types=1);

mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
$db = new mysqli('127.0.0.1', 'webapp_user', 'Str0ngP4ssw0rdB*12@1', 'developers');
$db->set_charset('utf8mb4');

$username = 'developer';
$passwordHash = password_hash('DeveloperPortal2022!', PASSWORD_DEFAULT);
$displayName = 'Developer Account';
$stmt = $db->prepare('INSERT INTO developer_users (username,password_hash,display_name) VALUES (?,?,?) ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash),display_name=VALUES(display_name)');
$stmt->bind_param('sss', $username, $passwordHash, $displayName);
$stmt->execute();
echo "Developer account seed: PASS\n";
