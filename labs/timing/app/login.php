<?php
declare(strict_types=1);
session_start();
require_once __DIR__ . '/db.php';

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string)($_POST['username'] ?? ''));
    $password = (string)($_POST['password'] ?? '');

    if ($username === '' || $password === '') {
        $error = '请输入用户名和密码。';
    } else {
        $stmt = get_db()->prepare('SELECT id, username, password_hash, role, display_name, email FROM users WHERE username = ? LIMIT 1');
        $stmt->execute([$username]);
        $user = $stmt->fetch();

        if ($user && password_verify($password, (string)$user['password_hash'])) {
            session_regenerate_id(true);
            $_SESSION['user_id'] = (int)$user['id'];
            $_SESSION['username'] = (string)$user['username'];
            $_SESSION['role'] = (string)$user['role'];
            header('Location: /profile.php');
            exit;
        }
        $error = '用户名或密码错误。';
    }
}
?><!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>登录 - Timing</title>
  <link rel="stylesheet" href="/assets/style.css">
</head>
<body>
  <nav class="navbar">
    <a class="brand" href="/index.php">Timing</a>
    <div>
      <a href="/login.php">登录</a>
      <a href="/profile.php">个人资料</a>
    </div>
  </nav>
  <main class="container">
    <div class="card narrow">
      <h1>登录</h1>
      <?php if ($error !== ''): ?>
        <div class="alert" role="alert"><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></div>
      <?php endif; ?>
      <form method="post" action="/login.php">
        <div class="form-group">
          <label for="username">用户名</label>
          <input id="username" type="text" name="username" required autocomplete="username">
        </div>
        <div class="form-group">
          <label for="password">密码</label>
          <input id="password" type="password" name="password" required autocomplete="current-password">
        </div>
        <button type="submit">登录</button>
      </form>
    </div>
  </main>
</body>
</html>
