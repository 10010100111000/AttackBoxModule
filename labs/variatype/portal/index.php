<?php
require_once __DIR__ . '/auth.php';
if (isset($_SESSION['user'])) {
    header('Location: /dashboard.php');
    exit();
}
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = $_POST['username'] ?? '';
    $password = $_POST['password'] ?? '';
    if (isset($USERS[$username]) && password_verify($password, $USERS[$username])) {
        $_SESSION['user'] = $username;
        header('Location: /dashboard.php');
        exit();
    }
    $error = 'Invalid username or password.';
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Internal Validation Portal</title><link rel="stylesheet" href="/styles.css"></head><body class="login"><main class="login-card"><p class="eyebrow">VARIATYPE / CLIENT SERVICES</p><h1>Internal Validation Portal</h1><p class="muted">Sign in to review font submissions and client deliveries.</p><?php if ($error): ?><div class="alert"><?= htmlspecialchars($error, ENT_QUOTES) ?></div><?php endif; ?><form method="post"><label>Username<input name="username" autocomplete="username" required></label><label>Password<input type="password" name="password" autocomplete="current-password" required></label><button type="submit">Sign in</button></form><small>Validation services · Reference VT-VALID-2.1.4</small></main></body></html>