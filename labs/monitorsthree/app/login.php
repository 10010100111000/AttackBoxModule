<?php
session_start();
require_once __DIR__ . '/admin/db.php';
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $identity = $_POST['username'] ?? '';
    $stmt = $pdo->prepare('SELECT id,username,name,position FROM users WHERE (username=? OR email=?) AND password=? LIMIT 1');
    $stmt->execute([$identity, $identity, md5($_POST['password'] ?? '')]);
    $user = $stmt->fetch();
    if ($user) {
        $_SESSION['admin_id'] = $user['id'];
        $_SESSION['admin_name'] = $user['name'];
        header('Location: /admin/dashboard.php'); exit;
    }
    $error = 'The username or password was not recognized.';
}
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Client Portal | MonitorsThree</title><link rel="stylesheet" href="/assets/site.css"></head><body><main class="hero"><h1>Welcome back</h1><p>Sign in to review service activity and account information.</p><?php if($error): ?><p><?=htmlspecialchars($error)?></p><?php endif; ?><form method="post"><p><label>Username or email <input name="username" required></label></p><p><label>Password <input type="password" name="password" required></label></p><button class="button">Sign in</button></form><a href="/forgot_password.php">Forgot your password?</a></main></body></html>
