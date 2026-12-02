<?php
require_once __DIR__ . '/bootstrap.php';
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
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Login</title></head><body>
<h1>Sign in</h1><p><?= h($error) ?></p>
<form method="post"><label>Username <input name="username" required></label><br>
<label>Password <input name="password" type="password" required></label><br>
<button type="submit">Sign in</button></form><p><a href="/">Home</a></p></body></html>
