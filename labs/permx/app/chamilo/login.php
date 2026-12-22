<?php
require __DIR__ . '/main/inc/portal.lib.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: /index.php', true, 302);
    exit;
}

$username = trim((string) ($_POST['username'] ?? ''));
$password = (string) ($_POST['password'] ?? '');

$statement = permx_db()->prepare(
    'SELECT id, username, password_hash, first_name FROM users WHERE username = ? AND status = 1 LIMIT 1'
);
$statement->execute([$username]);
$user = $statement->fetch();

if (!$user || !password_verify($password, (string) $user['password_hash'])) {
    permx_flash('error', 'Invalid username or password.');
    $_SESSION['login_username'] = $username;
    header('Location: /index.php#login', true, 303);
    exit;
}

session_regenerate_id(true);
$_SESSION['user_id'] = (int) $user['id'];
permx_flash('success', 'Welcome back, ' . $user['first_name'] . '.');
header('Location: /index.php', true, 303);
exit;
