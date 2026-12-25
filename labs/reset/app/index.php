<?php
declare(strict_types=1);
session_start();
require_once __DIR__ . '/private_34eee5d2/db.php';
if (isset($_SESSION['admin'])) { header('Location: dashboard.php'); exit; }
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
 $username = trim((string)($_POST['username'] ?? ''));
 $password = (string)($_POST['password'] ?? '');
 $stmt = reset_db()->prepare('SELECT * FROM users WHERE username = :username');
 $stmt->bindValue(':username', $username, SQLITE3_TEXT);
 $user = $stmt->execute()->fetchArray(SQLITE3_ASSOC);
 if ($user && (int)$user['is_admin'] === 1 && hash_equals((string)$user['password_hash'], sha1($password))) {
  session_regenerate_id(true); $_SESSION['admin'] = true; $_SESSION['username'] = $user['username'];
  header('Location: dashboard.php'); exit;
 }
 $error = 'Invalid username or password';
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Admin Login</title><link rel="stylesheet" href="assets/app.css"></head><body>
<main class="login-card"><header class="card-header">Admin Login</header><section class="card-body">
<?php if ($error !== ''): ?><div class="alert" role="alert"><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></div><?php endif; ?>
<form method="post" action="index.php"><label for="username">Username</label><input id="username" name="username" type="text" autocomplete="username" required><label for="password">Password</label><input id="password" name="password" type="password" autocomplete="current-password" required><button class="primary-button" type="submit">Login</button></form>
<p class="forgot-link"><button id="forgotPasswordLink" class="link-button" type="button">Forgot Password?</button></p></section></main>
<div id="resetModal" class="modal-backdrop" hidden><section class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="resetTitle"><header class="modal-header"><h2 id="resetTitle">Reset Password</h2><button id="closeResetModal" class="modal-close" type="button" aria-label="Close">&times;</button></header><div class="modal-body"><form id="resetPasswordForm"><label for="resetUsername">Enter your username</label><input id="resetUsername" name="username" type="text" autocomplete="username" required><button class="primary-button" type="submit">Send Reset Email</button></form><p id="resetMessage" class="reset-message" aria-live="polite"></p></div></section></div>
<script src="assets/app.js"></script></body></html>
