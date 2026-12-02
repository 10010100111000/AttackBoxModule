<?php
require_once __DIR__ . '/bootstrap.php';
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
            $_SESSION['username'] = $username;
            header('Location: /upload.php');
            exit;
        } catch (PDOException $exception) {
            $error = 'That username is already registered.';
        }
    }
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Register</title></head><body>
<h1>Create an account</h1><p><?= h($error) ?></p>
<form method="post"><label>Username <input name="username" required></label><br>
<label>Password <input name="password" type="password" required></label><br>
<button type="submit">Register</button></form><p><a href="/">Home</a></p></body></html>
