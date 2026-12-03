<?php
require_once __DIR__ . '/includes/db.php';
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string)($_POST['username'] ?? '')); $password = (string)($_POST['password'] ?? '');
    if (!preg_match('/^[a-zA-Z0-9_]{3,32}$/', $username) || strlen($password) < 6) $error = 'Use a 3-32 character username and a password of at least six characters.';
    else {
        try { $stmt=$pdo->prepare('INSERT INTO users (username,password,role,money) VALUES (?,?,?,50000)'); $stmt->execute([$username,password_hash($password,PASSWORD_DEFAULT),'user']); header('Location: login.php'); exit; }
        catch (PDOException $e) { $error='That username is already registered.'; }
    }
}
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Register - Gavel</title><link rel="stylesheet" href="assets/site.css"></head><body><header><h1><a class="brand-link" href="index.php">Gavel Auction</a></h1><nav><a href="index.php">Home</a> <a href="bidding.php">Browse auctions</a> <a href="about.php">How it works</a></nav></header><main><h2>Register</h2><p class="error"><?=htmlspecialchars($error)?></p><form method="post"><label>Username <input name="username" required></label><label>Password <input type="password" name="password" required></label><button>Create account</button></form></main></body></html>
