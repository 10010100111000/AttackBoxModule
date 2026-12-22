<?php
session_start();
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/includes/db_connect.php';
$message = 'Missing activation code.';
$error = true;

if (isset($_GET['code'])) {
    $code = $_GET['code'];
    if (preg_match('/^[A-z0-9]{32}$/', $code)) {
        $lookup = pg_query_params($db_conn, 'SELECT id FROM users WHERE activation_code = $1 AND is_activated = FALSE', [$code]);
        if ($lookup && pg_num_rows($lookup) === 1) {
            $row = pg_fetch_assoc($lookup);
            pg_query_params($db_conn, 'UPDATE users SET is_activated = TRUE WHERE id = $1', [$row['id']]);
            $message = 'Account activated!';
            $error = false;
        } else {
            $message = 'Invalid activation code.';
        }
    } else {
        $message = 'Invalid activation code.';
    }
}
$theme = get_theme();
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BroScience : Activate</title><link rel="stylesheet" href="/styles/<?php echo h($theme); ?>.css"></head>
<body class="<?php echo h(get_theme_class($theme)); ?>">
<?php include __DIR__ . '/includes/navbar.php'; ?>
<main class="panel"><p class="eyebrow">ACCOUNT</p><h1>Activation</h1><p class="notice <?php echo $error ? 'error' : ''; ?>"><?php echo h($message); ?></p><p><a href="/login.php">Continue to login</a></p></main>
</body></html>
