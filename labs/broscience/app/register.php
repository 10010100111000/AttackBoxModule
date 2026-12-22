<?php
session_start();
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/includes/db_connect.php';
$message = '';
$error = false;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim($_POST['username'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $password = $_POST['password'] ?? '';
    $password_confirm = $_POST['password-confirm'] ?? '';

    if ($username === '' || $email === '' || $password === '') {
        $message = 'Please complete all fields.';
        $error = true;
    } elseif ($password !== $password_confirm) {
        $message = 'The passwords do not match.';
        $error = true;
    } else {
        $activation_code = generate_activation_code();
        $password_hash = md5($db_salt . $password);
        $query = 'INSERT INTO users (username, password, email, activation_code) VALUES ($1, $2, $3, $4)';
        $result = pg_query_params($db_conn, $query, [$username, $password_hash, $email, $activation_code]);
        if ($result) {
            $message = 'Registration successful. Please check your email to activate your account.';
            // TODO: Send the activation email. The original application never implemented delivery.
        } else {
            $message = 'Unable to create the account. Please choose another username.';
            $error = true;
        }
    }
}
$theme = get_theme();
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BroScience : Register</title><link rel="stylesheet" href="/styles/<?php echo h($theme); ?>.css"></head>
<body class="<?php echo h(get_theme_class($theme)); ?>">
<?php include __DIR__ . '/includes/navbar.php'; ?>
<main class="panel">
    <p class="eyebrow">JOIN THE COMMUNITY</p><h1>Create an account</h1>
    <?php if ($message !== ''): ?><p class="notice <?php echo $error ? 'error' : ''; ?>"><?php echo h($message); ?></p><?php endif; ?>
    <form method="post" action="/register.php">
        <label class="form-field">Username<input name="username" required maxlength="32" value="<?php echo h($_POST['username'] ?? ''); ?>"></label>
        <label class="form-field">Email<input type="email" name="email" required value="<?php echo h($_POST['email'] ?? ''); ?>"></label>
        <label class="form-field">Password<input type="password" name="password" required></label>
        <label class="form-field">Confirm password<input type="password" name="password-confirm" required></label>
        <button class="button" type="submit">Register</button>
    </form>
</main>
</body></html>
