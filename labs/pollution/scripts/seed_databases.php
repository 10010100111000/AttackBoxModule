<?php
declare(strict_types=1);
mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
$db = new mysqli('127.0.0.1', 'webapp_user', 'Str0ngP4ssw0rdB*12@1', 'developers');
$db->set_charset('utf8mb4');

$name = 'developer';
$hash = password_hash('DeveloperPortal2022!', PASSWORD_DEFAULT);
$display = 'Developer Account';
$q = $db->prepare('INSERT INTO developer_users (username,password_hash,display_name) VALUES (?,?,?) ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash),display_name=VALUES(display_name)');
$q->bind_param('sss', $name, $hash, $display);
$q->execute();

$flag = trim(file_get_contents('/opt/pollution/flags/web.txt'));
$q = $db->prepare('SELECT id FROM integration_records WHERE service_name=? LIMIT 1');
$service = 'Pollution API';
$q->bind_param('s', $service);
$q->execute();
$row = $q->get_result()->fetch_assoc();
$environment = 'production';
$release = 'release-2022.12';
$status = 'active';
if ($row) {
    $q = $db->prepare('UPDATE integration_records SET environment=?,release_reference=?,integration_token=?,status=? WHERE id=?');
    $q->bind_param('ssssi', $environment, $release, $flag, $status, $row['id']);
} else {
    $q = $db->prepare('INSERT INTO integration_records (service_name,environment,release_reference,integration_token,status) VALUES (?,?,?,?,?)');
    $q->bind_param('sssss', $service, $environment, $release, $flag, $status);
}
$q->execute();
echo "Database seed completed\n";
