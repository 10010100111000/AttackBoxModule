<?php
session_start();
if (!isset($_SESSION['id'])) { header('Location: /login.php'); exit; }
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/includes/db_connect.php';
$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $email = trim($_POST['email'] ?? '');
    $result = pg_query_params($db_conn, 'UPDATE users SET email = $1 WHERE id = $2', [$email, (int)$_SESSION['id']]);
    $message = $result ? 'Profile updated.' : 'Unable to update profile.';
}
$theme = get_theme();
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BroScience : Account</title><link rel="stylesheet" href="/styles/<?php echo h($theme); ?>.css"></head>
<body class="<?php echo h(get_theme_class($theme)); ?>"><?php include __DIR__ . '/includes/navbar.php'; ?>
<main class="panel"><p class="eyebrow">ACCOUNT SETTINGS</p><h1>Update profile</h1><?php if ($message): ?><p class="notice"><?php echo h($message); ?></p><?php endif; ?>
<form method="post"><label class="form-field">Email<input type="email" name="email" required></label><button class="button">Save changes</button></form></main></body></html>
