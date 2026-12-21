<?php
declare(strict_types=1);
session_start();
require_once __DIR__ . '/db.php';

if (!isset($_SESSION['user_id'])) {
    header('Location: /login.php');
    exit;
}

$stmt = get_db()->prepare('SELECT id, username, role, display_name, email FROM users WHERE id = ? LIMIT 1');
$stmt->execute([(int)$_SESSION['user_id']]);
$user = $stmt->fetch();

if (!$user) {
    header('Location: /logout.php');
    exit;
}
?><!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>个人资料 - Timing</title>
  <link rel="stylesheet" href="/assets/style.css">
</head>
<body>
  <nav class="navbar">
    <a class="brand" href="/index.php">Timing</a>
    <div>
      <a href="/profile.php">个人资料</a>
      <a href="/logout.php">退出登录</a>
    </div>
  </nav>
  <main class="container">
    <div class="card">
      <h1>个人资料</h1>
      <p class="meta">
        用户名：<strong><?= htmlspecialchars((string)$user['username'], ENT_QUOTES, 'UTF-8') ?></strong>
        · 角色：<strong><?= htmlspecialchars((string)$user['role'], ENT_QUOTES, 'UTF-8') ?></strong>
      </p>
      <form method="post" action="/profile_update.php">
        <div class="form-group">
          <label for="display_name">显示名称</label>
          <input id="display_name" type="text" name="display_name" value="<?= htmlspecialchars((string)$user['display_name'], ENT_QUOTES, 'UTF-8') ?>" required>
        </div>
        <div class="form-group">
          <label for="email">邮箱</label>
          <input id="email" type="email" name="email" value="<?= htmlspecialchars((string)$user['email'], ENT_QUOTES, 'UTF-8') ?>" required>
        </div>
        <button type="submit">保存更改</button>
      </form>
    </div>
  </main>
</body>
</html>
