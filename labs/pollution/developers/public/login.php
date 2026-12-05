<?php
declare(strict_types=1);
require_once dirname(__DIR__) . '/bootstrap.php';

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string)($_POST['username'] ?? ''));
    $password = (string)($_POST['password'] ?? '');
    $stmt = developer_db()->prepare('SELECT id,username,password_hash,display_name FROM developer_users WHERE username=? LIMIT 1');
    $stmt->bind_param('s', $username);
    $stmt->execute();
    $user = $stmt->get_result()->fetch_assoc();
    if ($user && password_verify($password, $user['password_hash'])) {
        session_regenerate_id(true);
        $_SESSION['auth'] = true;
        $_SESSION['username'] = $user['username'];
        $_SESSION['display_name'] = $user['display_name'];
        header('Location: /index.php?page=home', true, 303);
        exit;
    }
    $error = 'The developer account could not be authenticated.';
}
?><!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Developer Portal Login</title><link rel="stylesheet" href="/assets/portal.css"></head><body class="login-page"><main class="login-card"><a class="portal-brand" href="/login.php">COLLECT <span>DEVELOPER PORTAL</span></a><p class="eyebrow">RESTRICTED WORKSPACE</p><h1>Sign in to your developer account</h1><p class="muted">Use your assigned developer credentials to review API projects and integration status.</p><?php if ($error !== ''): ?><div class="error"><?=dev_h($error)?></div><?php endif; ?><form method="post"><label>Username<input name="username" autocomplete="username" required></label><label>Password<input type="password" name="password" autocomplete="current-password" required></label><button>Continue</button></form><small>Access is monitored by the Collect integration team.</small></main></body></html>
