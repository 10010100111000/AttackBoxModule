<?php
session_start();
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/includes/db_connect.php';
$message = '';
$error = false;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim($_POST['username'] ?? '');
    $password = md5($db_salt . ($_POST['password'] ?? ''));
    $query = 'SELECT id, username, is_activated::int, is_admin::int FROM users WHERE username = $1 AND password = $2';
    $result = pg_query_params($db_conn, $query, [$username, $password]);
    if ($result && pg_num_rows($result) === 1) {
        $user = pg_fetch_assoc($result);
        if ((int)$user['is_activated'] === 1) {
            $_SESSION['id'] = (int)$user['id'];
            $_SESSION['username'] = $user['username'];
            $_SESSION['is_admin'] = (int)$user['is_admin'];
            header('Location: /index.php');
            exit;
        }
        $message = 'Your account has not been activated.';
        $error = true;
    } else {
        $message = 'Invalid username or password.';
        $error = true;
    }
}
$theme = get_theme();
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BroScience : Login</title><link rel="stylesheet" href="/styles/<?php echo h($theme); ?>.css"></head>
<body class="<?php echo h(get_theme_class($theme)); ?>">
<?php include __DIR__ . '/includes/navbar.php'; ?>
<main class="panel"><p class="eyebrow">WELCOME BACK</p><h1>Log in</h1>
<?php if ($message !== ''): ?><p class="notice <?php echo $error ? 'error' : ''; ?>"><?php echo h($message); ?></p><?php endif; ?>
<form method="post" action="/login.php">
    <label class="form-field">Username<input name="username" required></label>
    <label class="form-field">Password<input type="password" name="password" required></label>
    <button class="button" type="submit">Log in</button>
</form><p>New here? <a href="/register.php">Create an account</a>.</p></main>
</body></html>
