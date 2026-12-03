<?php
require_once __DIR__ . '/includes/db.php';
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string)($_POST['username'] ?? ''));
    $password = (string)($_POST['password'] ?? '');
    $stmt = $pdo->prepare('SELECT id,username,password,role,money FROM users WHERE username = ?');
    $stmt->execute([$username]); $user = $stmt->fetch();
    if ($user && password_verify($password, $user['password'])) {
        unset($user['password']); $_SESSION['user'] = $user; header('Location: index.php'); exit;
    }
    $error = 'Invalid username or password.';
}
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Login - Gavel</title><link rel="stylesheet" href="assets/site.css"></head><body><header><h1><a class="brand-link" href="index.php">Gavel Auction</a></h1><nav><a href="index.php">Home</a> <a href="bidding.php">Browse auctions</a> <a href="about.php">How it works</a></nav></header><main><h2>Login</h2><p class="error"><?=htmlspecialchars($error)?></p><form method="post"><label>Username <input name="username" required></label><label>Password <input type="password" name="password" required></label><button>Login</button></form><a href="register.php">Create an account</a></main></body></html>
