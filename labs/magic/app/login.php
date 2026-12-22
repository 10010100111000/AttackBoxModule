<?php
session_start();
if (!empty($_SESSION['logged_in'])) { header('Location: upload.php'); exit; }
$errorMessage = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    require_once __DIR__ . '/db.php5';
    $username = isset($_POST['username']) ? $_POST['username'] : '';
    $password = isset($_POST['password']) ? $_POST['password'] : '';
    try {
        $database = Database::connect();
        $query = "SELECT * FROM login WHERE username = '" . $username . "' AND password = '" . $password . "'";
        $statement = $database->query($query);
        $user = $statement ? $statement->fetch(PDO::FETCH_ASSOC) : false;
        if ($user) {
            $_SESSION['logged_in'] = true;
            $_SESSION['username'] = $user['username'];
            header('Location: upload.php');
            exit;
        }
        $errorMessage = 'The username or password was not recognised.';
    } catch (PDOException $exception) {
        $errorMessage = 'The archive is temporarily unavailable.';
    }
}
$pageTitle = 'Magic — Member login';
require __DIR__ . '/includes/header.php';
?>
<header class="major">
    <p class="eyebrow">MEMBERS AREA</p>
    <h1>Sign in</h1>
    <p>Only archive members can add photographs.</p>
</header>
<section class="form-panel">
    <?php if ($errorMessage !== ''): ?>
        <p class="notice error" role="alert"><?= htmlspecialchars($errorMessage, ENT_QUOTES, 'UTF-8') ?></p>
    <?php endif; ?>
    <form method="post" action="login.php">
        <div class="fields">
            <div class="field"><label for="username">Username</label><input type="text" name="username" id="username" autocomplete="username" required /></div>
            <div class="field"><label for="password">Password</label><input type="password" name="password" id="password" autocomplete="current-password" required /></div>
        </div>
        <ul class="actions">
            <li><button type="submit" class="primary">Sign in</button></li>
            <li><a href="index.php" class="button">Back to gallery</a></li>
        </ul>
    </form>
</section>
<?php require __DIR__ . '/includes/footer.php'; ?>
