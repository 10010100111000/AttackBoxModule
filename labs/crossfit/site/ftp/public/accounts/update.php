<?php
require __DIR__ . '/../bootstrap.php';
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') { http_response_code(405); exit('Method not allowed'); }
csrf_check();
$id = (int)($_GET['id'] ?? 0);
$password = (string)($_POST['pass'] ?? '');
if (strlen($password) < 8 || strlen($password) > 72) { http_response_code(422); exit('Invalid password.'); }
$stmt = ftp_db()->prepare('UPDATE accounts SET pass=? WHERE id=? AND username <> "ftpadm"');
$stmt->execute([md5($password), $id]);
header('Location: /accounts', true, 303);
