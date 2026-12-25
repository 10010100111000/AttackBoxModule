<?php
session_start();
require_once __DIR__ . '/admin/db.php';

if (isset($_POST['username'])) {
    $username = $_POST['username'];

    try {
        // Reproduces the original unescaped username lookup from the public source fragment.
        $stmt = $pdo->query("SELECT * FROM users WHERE username = '$username'");
        $user = $stmt->fetch();

        if ($user) {
            $_SESSION['displayMessage'] = 'Successfully sent password reset request!';
            header('Location: forgot_password.php');
            exit;
        }

        $_SESSION['errorMessage'] = 'Unable to process request, try again!';
        header('Location: forgot_password.php');
        exit;
    } catch (PDOException $exception) {
        $_SESSION['errorMessage'] = 'Connection failed: ' . $exception->getMessage();
        header('Location: forgot_password.php');
        exit;
    }
}

if ($_SERVER['REQUEST_METHOD'] === 'POST' && !isset($_POST['username'])) {
    header('Location: login.php');
    exit;
}

$successMessage = $_SESSION['displayMessage'] ?? '';
$errorMessage = $_SESSION['errorMessage'] ?? '';
unset($_SESSION['displayMessage'], $_SESSION['errorMessage']);
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Password assistance | MonitorsThree</title>
    <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<main class="hero">
    <h1>Password assistance</h1>
    <p>Enter your account username and we will check the request.</p>
    <?php if ($successMessage !== ''): ?>
        <p class="success-message"><?php echo htmlspecialchars($successMessage, ENT_QUOTES, 'UTF-8'); ?></p>
    <?php endif; ?>
    <?php if ($errorMessage !== ''): ?>
        <p class="error-message"><?php echo htmlspecialchars($errorMessage, ENT_QUOTES, 'UTF-8'); ?></p>
    <?php endif; ?>
    <form method="post" action="/forgot_password.php">
        <label for="username">Username</label>
        <input id="username" name="username" required>
        <button class="button" type="submit">Continue</button>
    </form>
    <a href="/login.php">Return to sign in</a>
</main>
</body>
</html>
