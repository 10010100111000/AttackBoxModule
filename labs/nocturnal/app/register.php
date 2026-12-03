<?php
require_once __DIR__ . '/ui.php';
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string)($_POST['username'] ?? ''));
    $password = (string)($_POST['password'] ?? '');
    if (!preg_match('/^[a-zA-Z0-9_.-]{3,32}$/', $username) || strlen($password) < 8) {
        $error = 'Choose a valid username and a password of at least 8 characters.';
    } else {
        try {
            $stmt = db()->prepare('INSERT INTO users(username,password,role) VALUES(?,?,?)');
            $stmt->execute([$username, md5($password), 'user']);
            session_regenerate_id(true);
            $_SESSION['username'] = $username;
            header('Location: /upload.php');
            exit;
        } catch (PDOException $exception) {
            $error = 'That username is already registered.';
        }
    }
}
site_head('Register', current_user(), 'register');
?>
<section class="auth-card">
<span class="eyebrow">JOIN THE WORKSPACE</span><h1>Create an account</h1><p>Register to upload and share your documents with the Nocturnal team.</p>
<?php if ($error): ?><p class="notice error" role="alert"><?= h($error) ?></p><?php endif; ?>
<form method="post">
  <div class="form-field"><label for="username">Username</label><input id="username" name="username" required minlength="3" maxlength="32" autocomplete="username" pattern="[A-Za-z0-9_.-]{3,32}"></div>
  <div class="form-field"><label for="password">Password</label><input id="password" name="password" type="password" minlength="8" required autocomplete="new-password"></div>
  <button type="submit">Create account</button>
</form>
<p class="auth-switch">Already a member? <a href="/login.php">Sign in</a></p>
</section>
<?php site_foot(); ?>
