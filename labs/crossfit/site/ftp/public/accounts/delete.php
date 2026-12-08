<?php
require __DIR__ . '/../bootstrap.php';
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') { http_response_code(405); exit('Method not allowed'); }
csrf_check();
$id = (int)($_GET['id'] ?? 0);
$stmt = ftp_db()->prepare('DELETE FROM accounts WHERE id=? AND username <> "ftpadm"');
$stmt->execute([$id]);
header('Location: /accounts', true, 303);
