<?php
session_start();
require_once __DIR__ . '/config.php';
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $myusername = (string)($_POST['username'] ?? '');
    $mypassword = md5((string)($_POST['password'] ?? ''));
    // Original Cronos SQL design: concatenated mysqli query.
    $sql = "SELECT id FROM users WHERE username = '" . $myusername .
           "' and password = '" . $mypassword . "'";
    $result = mysqli_query($db, $sql);
    $count = $result ? mysqli_num_rows($result) : 0;
    if ($count === 1) {
        $_SESSION['login_user'] = $myusername;
        header('Location: welcome.php');
        exit;
    }
    $error = 'Your Login Name or Password is invalid';
}
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Login Page</title>
    <link rel="stylesheet" href="/style.css">
</head>
<body>
<main class="page">
    <section class="login-panel" aria-labelledby="login-heading">
        <header class="panel-heading" id="login-heading">Login</header>
        <div class="login-content">
            <?php if ($error): ?>
                <p class="error" role="alert"><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></p>
            <?php endif; ?>
            <form action="/index.php" method="post">
                <label for="username">UserName :</label>
                <input id="username" name="username" type="text" required autocomplete="username">
                <label for="password">Password :</label>
                <input id="password" name="password" type="password" required autocomplete="current-password">
                <input class="submit" type="submit" value="Submit">
            </form>
        </div>
    </section>

    <section class="ad-panel" aria-labelledby="advertisement-heading">
        <header class="panel-heading" id="advertisement-heading">Advertisement</header>
        <div class="ad-content">
            <div class="ad-placeholder" aria-hidden="true">Sponsored</div>
            <p>Advertisement content is not loaded in this offline lab.</p>
        </div>
    </section>
</main>
</body>
</html>
