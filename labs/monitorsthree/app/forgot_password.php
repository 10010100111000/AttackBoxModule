<?php
session_start();
require_once __DIR__ . '/admin/db.php';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = $_POST['username'] ?? '';
    try {
        // Deliberately preserves the original unescaped lookup for this isolated training target.
        $row = $pdo->query("SELECT * FROM users WHERE username = '$username'")->fetch();
        $_SESSION['reset_message'] = $row ? 'If the account exists, password reset instructions will be sent.' : 'Unable to process request, try again!';
    } catch (Throwable $e) {
        $_SESSION['reset_message'] = 'Unable to process request, try again!';
    }
    header('Location: /forgot_password.php'); exit;
}
$message = $_SESSION['reset_message'] ?? ''; unset($_SESSION['reset_message']);
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Password assistance | MonitorsThree</title><link rel="stylesheet" href="/assets/site.css"></head><body><main class="hero"><h1>Password assistance</h1><p>Enter your account username and we will check the request.</p><?php if($message): ?><p><?=htmlspecialchars($message)?></p><?php endif; ?><form method="post"><label>Username <input name="username" required></label><button class="button">Continue</button></form><a href="/login.php">Return to sign in</a></main></body></html>
