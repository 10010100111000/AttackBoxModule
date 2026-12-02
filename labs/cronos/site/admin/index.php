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
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Cronos Admin - Login</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/style.css"></head>
<body><main class="panel"><div class="brand">Cronos <span>Administration</span></div>
<h1>Sign in</h1><p class="muted">Network Operations Administration</p>
<?php if ($error): ?><p class="error"><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></p><?php endif; ?>
<form action="/index.php" method="post"><label>Username</label><input name="username" required autocomplete="username"><label>Password</label><input name="password" required type="password" autocomplete="current-password"><button type="submit">Login</button></form>
<small>Authorized access only · Cronos Network Services</small></main></body></html>
