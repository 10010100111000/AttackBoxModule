<?php
require_once __DIR__ . '/ui.php';
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string)($_POST['username'] ?? ''));
    $password = (string)($_POST['password'] ?? '');
    $stmt = db()->prepare('SELECT username FROM users WHERE username = ? AND password = ?');
    $stmt->execute([$username, md5($password)]);
    $user = $stmt->fetch();
    if ($user) {
        session_regenerate_id(true);
        $_SESSION['username'] = $user['username'];
        header('Location: ' . ($username === 'amanda' ? '/admin.php' : '/'));
        exit;
    }
    $error = 'Username or password incorrect.';
}
site_head('Sign in', current_user(), 'login');
?>
<section class="auth-card">
<span class="eyebrow">MEMBER ACCESS</span><h1>Sign in to Nocturnal</h1><p>Access your documents and team workspace.</p>
<?php if ($error): ?><p class="notice error" role="alert"><?= h($error) ?></p><?php endif; ?>
<form method="post">
  <div class="form-field"><label for="username">Username</label><input id="username" name="username" autocomplete="username" required maxlength="32"></div>
  <div class="form-field"><label for="password">Password</label><input id="password" name="password" type="password" autocomplete="current-password" required></div>
  <button type="submit">Sign in</button>
</form>
<p class="auth-switch">New here? <a href="/register.php">Create an account</a></p>
</section>
<?php site_foot(); ?>
